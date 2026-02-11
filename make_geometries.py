# Make a set of ACT DR6 compatible Fejer1 CAR geoemtries
import numpy as np, os
from pixell import enmap, utils

# Everything will be defined relative to a full-sky, 0.5 arcmin resolution map
# Ideally ref would have stayed at its default [0,0], but this choice leaves it
# compatible with ACT DR6, and unlike a dec offset, a ra offset doesn't affect
# our ability to do SHTs. But we can change this top line if we don't care about
# ACT compatibility, and all the derived geometries will follow.
act_compat = True
if act_compat: ref = [0,0.5*utils.arcmin/2]
else:          ref = [0,0]
shape, wcs = enmap.geometry2(res=0.5*utils.arcmin, proj="car", variant="fejer1", ref=ref)

bands_lf   = ["f030","f040"]
bands_main = ["f090","f150","f220","f280"]

cases = [
	#[name, down, dec1, dec2, ra1, ra2],
	["base",     None, None, None, None, [["",1,[]]]],
	["lat",       -76,   26, None, None, [["_30arcsec",1,bands_main],["_2arcmin", 4,bands_lf]]],
	["deep56",    -15,   11,  64,   -31, [["_30arcsec",1,bands_main],["_2arcmin", 4,bands_lf]]],
	["boss",       -4,   20,  245,  164, [["_30arcsec",1,bands_main],["_2arcmin", 4,bands_lf]]],
	# Sat version of main patch
	["sat",       -76,   26, None, None, [["_4arcmin",8,bands_main],["_16arcmin",32,bands_lf]]],
	# Sidelobe maps, e.g. Moon- and Sun-centered. Low resolution
	# because the sources themselves are extended. Variants not needed
	["sidelobe", None, None, None, None, [["",8,[]]]],
	# Focal plane. Right-handed
	["fplane_lat",-3.5, 3.5,   -4,    4, [["",1/2,[]]]],
]

for name, dec1, dec2, ra1, ra2, subs in cases:
	box = enmap.box(shape, wcs)
	if dec1 is not None: box[0,0] = dec1*utils.degree
	if dec2 is not None: box[1,0] = dec2*utils.degree
	if ra1  is not None: box[0,1] = ra1 *utils.degree
	if ra2  is not None: box[1,1] = ra2 *utils.degree
	oshape, owcs = enmap.subgeo(shape, wcs, box=box)
	for suffix, down, bands in subs:
		if down < 1: oshape, owcs = enmap.upgrade_geometry  (oshape, owcs, 1/down)
		else:        oshape, owcs = enmap.downgrade_geometry(oshape, owcs,   down)
		ofile = "%s%s.fits" % (name, suffix)
		print("Writing %s (%d,%d) %s" % (ofile, oshape[0], oshape[1], str(owcs)))
		enmap.write_map_geometry(ofile, oshape, owcs)
		# Make symlinks
		for band in bands:
			lfile = "%s_%s.fits" % (name, band)
			print("Symlink %s → %s" % (lfile, ofile))
			try: os.remove(lfile)
			except OSError: pass
			os.symlink(ofile, lfile)
