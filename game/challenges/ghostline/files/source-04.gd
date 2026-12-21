# bit 0 = A / left
# bit 1 = D / right
# bit 2 = W / accelerate
# bit 3 = S / brake or reverse
var keys := int(left) + 2*int(right) + 4*int(forward) + 8*int(back)
