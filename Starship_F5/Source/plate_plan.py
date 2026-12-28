"""Uncropped horizontal field width is measured in model metres. The
orthographic renders use a horizontal and vertical density consistent with
the denominator of the printed scale. Camera roll is in degrees.
"""
# code: visibility preset, frame, target Z, azimuth, elevation, roll,
#       width in metres, horizontal px, vertical px, scale denominator
SPECS={
    'lee':       (1,1,60.5,180,0,90,128,6144,960,400),
    'wind':      (1,1,60.5,0,0,90,128,6144,960,400),
    'section':   (37,1,60.5,180,0,90,128,6144,960,400),
    'b12_end':   (13,1,.50,0,-90,0,18,1080,1080,400),
    's30_end':   (10,120,86.5,0,-90,0,18,1080,1080,400),
    'hsr_end':   (48,120,76.27,0,90,0,18,1080,1080,400),
    'split':     (9,120,77.8,151,0,0,22.5,2700,3180,125),
    'pair':      (25,1,1.775,0,0,0,4.5,2700,2850,25),
    'forward':   (6,1,112.26,0,0,0,18.6,2790,2790,100),
    'coupon':    (29,1,.280,28,14,0,.936,2808,2700,5),
    'back':      (30,220,.7853,0,26.8833906867,0,.32,1152,1152,5)
}

def physical(code):
    width,px,py,scale=SPECS[code][-4:]
    return width*1000/scale,width*1000*py/(scale*px)

