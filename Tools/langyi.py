"""East gallery ripples in pond coordinates (cm), shared by still water and wakes."""
from copy import copy


slope = """
// Keep the relief on the open pond. Add two oblique, partially reflected
// trains as the prevailing wind dies at the long wall under the gallery.
float eastPond=smoothstep(-260.,1280.,P.y)*(1.-smoothstep(2220.,2910.,abs(P.x)));
eastPond*=smoothstep(-92.,103.,P.z)*(1.-Leaf.r)*(1.-smoothstep(20.,49.,footprint));
[branch] if(eastPond>0.)
{
    float across=2956.-P.y;
    float veil=sin(.0061*P.x-.011*across+.44*Sec);
    // Modulate phase along the crest, using the two already filtered
    // normals instead of another texture lookup.
    float bendEast=sin(.027*P.x-.012*P.y+.82*Sec)+.57*sin(.013*P.x+.023*P.y-.62*Sec);
    float spreadEast=clamp(8.*swell.y+4.*crossFlow.x,-1.4,1.4);
    float swellEast=.015*P.x+.037*P.y-4.95*Sec+.84*veil+1.14*bendEast+spreadEast;
    float eddyEast=.026*P.x-.048*P.y-5.74*Sec+.96*veil+1.25*sin(.017*P.y+.023*P.x+.64*Sec);
    float fromStone=.015*P.x+.037*across-4.95*Sec+.56*sin(.017*P.x-.39*Sec);
    float fanEast=.044*P.x-.056*P.y-6.64*Sec+.65*sin(swellEast)+.56*veil;
    float energy=.71+.23*veil+.12*cos(.007*P.x+.009*P.y-.28*Sec);
    float2 breezeEast=float2(.006,.015)*sin(swellEast);
    breezeEast+=float2(.008,-.019)*sin(fromStone)*(1.-smoothstep(40.,860.,across));
    breezeEast+=float2(.007,-.014)*sin(eddyEast)*(1.-smoothstep(9.,28.,footprint));
    breezeEast+=float2(.011,-.014)*sin(fanEast+spreadEast)*(1.-smoothstep(5.,20.,footprint));
    float capEast=.083*P.y-.013*P.x-7.17*Sec+.77*sin(eddyEast)+.68*bendEast;
    breezeEast+=float2(-.002,.012)*sin(capEast)*(1.-smoothstep(5.,19.,footprint));
    slope+=eastPond*energy*breezeEast*(1.-.65*Wash.z);
}
"""

rim = """
// The foreground needs reflected light as well as a displaced silhouette.
// Break up the sky contribution with the changing facet facing, keeping
// the sheltered strip, deep drawdown and lily-pad contact untouched.
float litEast=smoothstep(-260.,1280.,P.y)*(1.-smoothstep(2220.,2910.,abs(P.x)));
litEast*=smoothstep(-92.,103.,P.z)*(1.-Leaf.r)*(1.-smoothstep(16.,46.,Wave.w))*(1.-.8*Wash.z);
[branch] if(litEast>0.)
{
    float tiltEast=Wave.y*.97+Wave.x*.18;
    float windSide=sin(.013*P.x-.021*P.y+.75*sin(.009*P.y)+Wave.x*19.);
    float tipped=smoothstep(-.026,.034,tiltEast+.009*windSide);
    float catchLight=smoothstep(.009,.048,tiltEast-.25*Wave.x);
    float veilEast=litEast*(1.-.69*Shore.a)*(.82+.18*windSide);
    image*=1.+veilEast*(.46*tipped-.235);
    rim+=veilEast*(.006*tipped+.018*catchLight*catchLight)*(.55+.45*Sky.a);
}
float distanceEast=max(0.,3000.-toe-P.y);
float ledgeEast=(1.-smoothstep(275.,795.,distanceEast))*(1.-smoothstep(1960.,2750.,abs(P.x)));
ledgeEast*=smoothstep(-92.,103.,P.z)*(1.-Leaf.r)*(1.-smoothstep(12.,37.,Wave.w));
[branch] if(ledgeEast>0.)
{
    float underStone=1.-smoothstep(4.,95.,distanceEast);
    float drift=.017*P.x+.021*distanceEast+Wave.x*22.;
    float relief=.62*sin(drift)+.38*cos(.038*P.x-.015*distanceEast+Wave.y*17.);
    float bed=1.-smoothstep(45.,548.,distanceEast+49.*relief);
    float trace=sin(.073*distanceEast+.032*P.x+Wave.y*27.+relief);
    float crossed=sin(.052*distanceEast-.051*P.x+Wave.x*34.);
    float focus=1.-smoothstep(.09,.58+.037*Wave.w,abs(trace+.64*crossed));
    float lightEast=ledgeEast*smoothstep(.13,.58,Eye.z)*(1.-.9*underStone)*(1.-.78*Shore.a);
    image*=1.-.31*ledgeEast*underStone;
    image+=lightEast*lerp(float3(.004,.014,.015),float3(.041,.076,.046),bed)*(.72+.32*relief);
    rim+=lightEast*(.002+.019*bed)*focus*focus*(.38+.62*bright)*(1.-smoothstep(3.,12.,Wave.w));
}
"""


def finish(base):
    tide = copy(base)
    tide.slope += slope
    tide.rim += rim
    return tide
