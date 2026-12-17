// Six miniature ink rubbings, in River::Pages order. White pigment and
// transparent ground let the material and HUD tint the very same marks.
import {createRequire} from 'node:module'
import {homedir} from 'node:os'
import {join} from 'node:path'
import {mkdir} from 'node:fs/promises'
const require=createRequire(import.meta.url)
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node')
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}))
const line=(d,w=8,a=1)=>'<path d="'+d+'" stroke-width="'+w+'" opacity="'+a+'"/>'
const disk=(x,y,r,w=8)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" stroke-width="'+w+'"/>'
const water=(y,n=3)=>Array.from({length:n},(_,k)=>line('M'+(48+k*19)+' '+(y+k*20)+' q33 -14 66 0t66 0t66 0t66 0t66 0',8-k,.92-k*.18)).join('')
const mirror=d=>d+'<g transform="translate(480 0) scale(-1 1)">'+d+'</g>'
const plates=[
    // A double waterline on the stone gauge. Short bevels, incised
    // ornaments and split contour strokes survive on the full-size paper.
    line('M177 37L201 25H282L304 37 M224 66V75 M269 76V189 M281 85V175 M177 99L162 129 M308 109L318 132',5,.84)+
    line('M190 211V65H290V198 M169 64V44H310V64Z M201 86H251 M201 111H232 M201 137H251 M201 163H232',13)+
    line('M96 158L175 155 M294 155L373 152 M84 182L182 177 M298 177L419 170',11)+
    line('M124 148l10 -20 9 19 M353 145l9 -33 12 33',6)+water(217),
    // A pavilion above a reflected return character
    line('M57 73Q138 70 204 32 M275 32Q339 67 423 73 M110 93H363 M114 140H179 M299 140H366 M143 149V223 M337 149V223 M106 218H161 M320 218H375',5,.89)+
    Array.from({length:13},(_,i)=>line('M'+(130+i*18)+' 95l'+(i-6)*3+' '+(-12-22*Math.sin(i*Math.PI/12)),4,.76)).join('')+
    line('M45 88Q166 86 212 37H268Q314 86 435 88Q415 111 379 110H101Q65 111 45 88Z M99 127H381 M131 132V229 M349 132V229',12)+
    line('M201 162V208 M233 153Q238 237 195 257 M260 169H312V244 M259 208H307 M257 244H311',14)+
    line('M52 246q30 -15 60 0t58 0 M320 248q30 -14 60 0t54 0 M83 269H148 M335 270H400',7),
    // Channels face opposite directions on the bronze dish
    Array.from({length:24},(_,i)=>'<g transform="rotate('+(i*15)+' 240 156)">'+line('M231 52l9 -7 9 7',4)+'</g>').join('')+
    line('M191 124Q170 152 188 179L205 168 M289 188Q310 160 292 133L275 144 M211 104L249 119L276 98 M208 192L236 211L270 198',5,.74)+
    disk(240,156,119,13)+disk(240,156,94,6)+disk(240,156,25,12)+
    line('M222 138L184 101L113 102L78 67 M258 174L300 214L380 215L411 244',15)+
    line('M75 101L73 62L113 64 M373 248L415 250V208 M215 78H264 M214 233H265',8)+
    line('M199 157H136 M280 157H345',6),
    // Four arms of the bridge over an arched stone opening
    mirror(line('M55 109H185 M46 82H109 M63 154H170 M86 163H154 M104 179L135 192 M86 210H153 M175 228L190 222 M205 149H233 M211 160H234',5))+
    line('M220 45H260 M210 52H270 M207 71H272 M212 211Q240 197 268 211 M199 225H281',6,.78)+
    line('M37 119L197 115L215 60H265L283 115L443 119V145H297L280 177H200L183 145H37Z',12)+
    line('M55 94H182 M298 94H425 M76 80V113 M152 80V113 M328 80V113 M404 80V113 M225 83H254 M217 102H263 M203 134H277',8)+
    mirror(line('M96 146V215H142V146 M167 217Q167 174 208 175 M184 220Q184 192 215 191',10))+
    water(238,2),
    // Animal mask and its displaced reflection
    mirror(line('M140 67Q133 22 177 35Q196 45 184 52L159 48 M113 68L142 92L131 78 M154 104Q154 136 186 137L191 122 M194 145L204 147 M185 154L156 164 M190 166L170 181 M219 98L240 117L240 149 M218 78L240 90',6))+
    line('M215 138L226 151H254L265 138 M218 180L240 191L262 180 M115 212L164 213 M330 257H381',5,.85)+
    mirror(line('M236 83Q202 38 147 70L93 45Q94 99 146 120L171 163L199 174 M180 86L218 114L177 109 M204 158L218 139',12))+
    line('M213 164Q240 187 268 164 M57 198Q122 186 191 199T325 199T432 196',8)+
    line('M146 220L182 244L212 249L270 216L333 226L368 213 M196 222L209 230L226 220 M252 244L295 237',10,.72),
    // Hanging chime, ringing tongue and delayed echo
    mirror(line('M193 154Q204 118 224 117 M185 163H240 M181 183H240 M213 104H240 M162 81L147 67 M134 198L119 210 M203 212L225 230 M129 245L191 247',5))+
    line('M214 135L240 151L266 135 M224 72H257 M185 230L217 231',6,.72)+
    disk(240,53,17,9)+line('M240 70V87 M207 92H273 M231 121H249 M181 174H299 M240 203V251',10)+
    mirror(line('M215 92Q183 97 180 138L170 172L148 193Q197 211 240 199 M144 104Q107 141 136 169 M107 85Q57 132 91 181',12))+
    disk(240,252,14,9)+line('M138 239L174 236 M289 244H367 M259 268L338 265 M118 261H195',7,.65)
]
const art=plates.map((x,i)=>'<g transform="translate('+(i%4*512)+' '+(Math.floor(i/4)*512)+') scale(1.06666667 1.6)">'+x+'</g>').join('')
const svg='<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="1024" fill="none" stroke="white" stroke-linejoin="round" stroke-linecap="round">'+art+'</svg>'
const {data,info}=await sharp(Buffer.from(svg)).ensureAlpha().raw().toBuffer({resolveWithObject:true})
let seed=1729
for(let i=0;i<data.length;i+=4){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    const gray=seed/4294967296
    data[i]=data[i+1]=data[i+2]=255
    data[i+3]=Math.round(data[i+3]*(gray<.044 ? .2 : .83+.17*gray))
}
await mkdir('Saved/Liumo',{recursive:true})
await sharp(data,{raw:info}).png().toFile('Saved/Liumo/T_Liumo.png')
console.log('JC_LIUMO_PLATES',plates.length,info.width,info.height)
