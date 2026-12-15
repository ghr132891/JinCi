"""Common world-space cloud coordinates, drift, colour and coverage for sky and pools."""

PLANE = """
return P.xy*.00000364+float2(.00103,-.00037)*Sec+float2(.19,.31);
"""

SHEAR = """
return float2(U.x*.78-U.y*1.21,U.x*1.32+U.y*.8)+float2(-.00045,.00017)*Sec;
"""

VEIL = """
float3 d=-normalize(Eye.xyz);
float h=saturate(d.z);
float fade=smoothstep(.061,.31,h);
float side=saturate(dot(d,float3(-.78,-.525,.342)));
float density=.76*Mass.x+.24*Curls.x+.08*(Curls.b-.5);
float cover=smoothstep(.46,.77,density);
float silver=pow(side,12.);
float light=.72+.67*(Mass.g-.5)+.18*(Curls.g-.5)+.16*silver;
float3 shade=lerp(float3(.40,.52,.65),float3(.185,.34,.56),smoothstep(.08,.72,h));
float3 cloud=lerp(float3(.71,.75,.78),float3(1.57,1.36,1.04),saturate(light));
cloud*=.86+.52*(Mass.g-.5)+.18*(Curls.g-.5);
float opacity=fade*(.34+.49*cover);
return float4(lerp(shade,cloud,cover),opacity*(1.-.78*pow(side,160.)));
"""
