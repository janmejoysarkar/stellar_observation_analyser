#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
2024-12-02 14:54:00
@author: janmejoyarch
@hostname: suitpoc1

DESCRIPTION
"""
import glob
import os
import numpy as np
from astropy.io import fits
import matplotlib.pyplot as plt


def l0_preprocess(data):
    '''
    Preprocess level 0 4k images.
    - Bias correction
    - Image reshaping
    - Image orientation
    INPUT: level 0 2k image data
    OUTPUT: processed image data
    '''
    if (data.shape[0]==4136): #Check if the data is 4k level0
        data-= np.median(data[:,:60])
        data= data[20:-20, 64:-64]
        data=data.T
    elif (data.shape[0]==2068): # Check if data is  2k level0
        data-= np.median(data[:,:30])
        data= data[10:-10, 32:-32]
        data=data.T
    else:
        data=data #For level 1 data entry
    return data

def stack(files, operation=None):
    '''
    Stack function for images.
    INPUT:
        files: List of filenames
        operation: Nature of Stack
                   - Mean
                   - Median
                   - None returns array of loaded images
    OUTPUT:
        stacked image or image array, header of last image
    '''
    ls=[]
    for file in files:
        hdul= fits.open(file)
        data=hdul[0].data
        data= l0_preprocess(data) #Calibrates L0 data 
        ls.append(data)
    arr= np.array(ls) #array of loaded images
    if operation=='mean':
        output= np.mean(arr, axis=0)
    elif operation=='median':
        output= np.median(arr, axis=0)
    else:
        output=arr #returns the array of all loaded images
    head= hdul[0].header #Header of the last image in stack
    return output, head

if __name__=='__main__':
    PLOT=False
    date="12/02" #Date of data 
    data_path=os.path.join('/home/janmejoyarch/sftp_drive/suit_data/level0fits/2024/', date)
    ftr_name= 'NB07'
    project_path=os.path.abspath("../..")
    sav= os.path.join(project_path, f"data/processed/{date}")
    if not os.path.exists(sav):
        os.makedirs(sav)
    subfiles=sorted(glob.glob(os.path.join(data_path,f'starcal1/*{ftr_name}.fits')))
    STACK_SIZE=20
    blocks= len(subfiles)//STACK_SIZE
    for i in range(blocks-1):
        filelist= subfiles[STACK_SIZE*i: STACK_SIZE*(i+1)]
        subs_stack, hdr= stack(filelist, 'median')
        print(i)
        fits.writeto(os.path.join(sav, f'stack_{STACK_SIZE}_{os.path.basename(filelist[-1])}'), 
                     subs_stack, header= hdr, overwrite=True)
    if PLOT:
        plt.imshow(subs_stack-master_dark, cmap='gist_heat', origin='lower'); plt.show()
