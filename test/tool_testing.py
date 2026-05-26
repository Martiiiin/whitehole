import numpy as np

x = np.array([0, 1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 5, 6, 7, 8, 7, 6])
#             -  -  -  M  -  -  m  -  -  -  -  -  -  -  M  -  -
dx = np.diff(x)
dx = np.where(dx > 0, 1, -1)
dxs = np.roll(dx, -1)
print(x)
print(dx)
print(dxs)
z = dx + dxs  # add dummy number at beggining and ignore last
z[-1] = 2
print(z)
# The positions for 0's are associated to extremes
# For determining whether an extreme at position i is a max or a min, see dx[i - 1] = 1 (Max) or -1 (Min)
# Obtein the indices where the extremes occur
z = z == 0
M = dx > 0
m = dx < 0
print(np.where(np.logical_and(z, m) == 1)[0] + 1)


