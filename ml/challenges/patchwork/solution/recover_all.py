import torch, glob, os, sys
from torch import nn
from torch.nn import functional as F
import torch.optim as optim
from pathlib import Path
sys.path.insert(0,'.')
from client import LeNet
from PIL import Image

net=LeNet(); net.load_state_dict(torch.load('global.pt',weights_only=True)); net=net.eval()

def analytic_h(grads):
    db=grads[7]; dW=grads[6]
    c=int(db.abs().argmax().item())
    return dW[c]/db[c]

def recover(grads, label, steps=2000):
    ht=analytic_h(grads)
    z=torch.nn.Parameter(torch.zeros(1,1,32,32))
    opt=optim.LBFGS([z], max_iter=50, lr=1.0, line_search_fn='strong_wolfe')
    def closure():
        opt.zero_grad()
        x=torch.sigmoid(z)
        h=net.body(x).flatten(1)[0]
        loss=F.mse_loss(h,ht)
        loss.backward()
        return loss
    for _ in range(steps//50):
        loss=opt.step(closure)
    x=torch.sigmoid(z).detach().clamp(0,1)
    hloss=float(F.mse_loss(net.body(x).flatten(1)[0],ht))
    # full gradient matching refinement
    z2=torch.nn.Parameter(z.detach().clone())
    opt2=optim.LBFGS([z2], max_iter=50, lr=1.0, line_search_fn='strong_wolfe')
    target=list(grads)
    def closure2():
        opt2.zero_grad()
        x2=torch.sigmoid(z2)
        g=torch.autograd.grad(F.cross_entropy(net(x2),torch.tensor([label])),net.parameters(),retain_graph=True)
        loss=sum(F.mse_loss(a,b) for a,b in zip(g,target))
        loss.backward()
        return loss
    for _ in range(steps//50):
        loss2=opt2.step(closure2)
    x2=torch.sigmoid(z2).detach().clamp(0,1)
    g2=torch.autograd.grad(F.cross_entropy(net(x2),torch.tensor([label])),net.parameters())
    gloss=sum(float(F.mse_loss(a,b)) for a,b in zip(g2,target))
    return x2,hloss,gloss

patches={}
for f in sorted(glob.glob('updates/*.pt')):
    grads=torch.load(f,weights_only=True)
    label=int(grads[7].argmin().item())
    x,hloss,gloss=recover(grads,label)
    patches[label]=x
    arr=(x[0,0].numpy()*255).astype('uint8')
    Image.fromarray(arr).save(f'/workspace/patchwork/patch_{label}.png')
    print(os.path.basename(f),"label",label,"hloss",round(hloss,8),"gloss",round(gloss,8), "range",round(float(x.min()),3),round(float(x.max()),3))

def grid(cols,rows,path):
    canvas=Image.new('L',(cols*32*4,rows*32*4))
    for lab,x in patches.items():
        r=lab//cols; c=lab%cols
        img=Image.fromarray((x[0,0].numpy()*255).astype('uint8')).resize((128,128))
        canvas.paste(img,(c*128,r*128))
    canvas.save(path)

grid(5,2,'/workspace/patchwork/grid_5x2.png')
grid(2,5,'/workspace/patchwork/grid_2x5.png')
grid(10,1,'/workspace/patchwork/grid_10x1.png')
