curl -sSL -o connection.yaml '<instancer download url>'
export KUBECONFIG=$PWD/connection.yaml
kubectl auth whoami
kubectl auth can-i --list
