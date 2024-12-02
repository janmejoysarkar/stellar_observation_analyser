import numpy as np
from astropy.io import fits
import matplotlib.pyplot as plt
import glob,os

data_dir= '/home/janmejoyarch/sftp_drive/suit_data/level1fits/2024/11/25/normal_2k'
filelist= sorted(glob.glob(f'{data_dir}/*T07.*'))[:100]
print(filelist)
canvas= np.zeros((200,200))
vmx=500
for file in filelist:
    canvas += fits.open(file)[0].data[1400:1600, 1000:1200]
    vmx+=500
    plt.imshow(canvas, origin='lower', vmin=0, vmax=vmx)
    plt.title(os.path.basename(file))
    plt.show()
