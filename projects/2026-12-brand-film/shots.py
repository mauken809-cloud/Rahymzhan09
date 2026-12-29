G=" Photorealistic cinematic film still, anamorphic 35mm lens, shallow depth of field, dramatic low-key lighting, deep blacks, warm gold highlights, subtle teal shadows, realistic skin texture, vertical composition. No text, no letters, no logos."
B="the same young Kazakh man from the reference image (same face, same hair, same small mole on left cheek)"
Y=B+", 16 years old, wearing a plain dark olive parka over a black hoodie"
H=B+", 16 years old, wearing a plain charcoal hoodie"
M=B+", now 21 years old, confident, wearing a plain black turtleneck and a long black wool coat"
HERO="Portrait of a 16 year old Kazakh teenage boy, slim oval face, high cheekbones, dark almond eyes, straight dark eyebrows, short thick black hair with textured fringe swept to the right, small mole on left cheek, calm serious expression, plain charcoal hoodie, neutral dark grey background, soft side light, head and shoulders, looking at camera."
# id: (needs hero, image prompt, motion prompt)
S={
"h1":(1,f"Small dim apartment room turned into a home clothing shop, {H}, holds out a plain black jacket on a hanger towards the camera with a slight confident smile, clothes rail behind him, one warm golden lamp, cinematic.","He raises the jacket on the hanger toward the camera, fabric swings, warm light flares, fast camera push in."),
"1a":(1,f"Wide shot on a snowy provincial railway platform at blue dawn, {Y}, stands with a backpack and one travel bag next to an old passenger train, steam and light snow, warm lamp glow, he looks small in the frame.","Steam drifts, snow falls, the young man takes a slow step forward and looks around, the train windows glow, slow camera push in."),
"1b":(1,f"Seen from behind, {Y}, with a backpack, walking alone across a large suspension bridge over a wide frozen river in winter dusk, city lights far away, snowflakes in the air.","The young man stands looking at the bridge, wind moves his coat and hood, snow falls, traffic lights move along the bridge, slow camera push in."),
"1c":(1,f"Close-up of {Y}, on a snowy evening city street, breath visible in cold air, warm golden street light bokeh behind him, he looks up with hope.","He breathes out visible breath, slowly raises his eyes, snow falls, golden bokeh lights, very slow push in."),
"1d":(1,f"Night, small dark student dormitory room, {H}, sits alone on the windowsill, looking out at the glowing city lights, one desk lamp, books on the table.","He slowly turns his head toward the window, curtains move slightly, city lights twinkle, slow camera drift."),
"2a":(1,f"Night, {H}, at a small desk under one warm lamp, writing ideas in a notebook, open plain laptop, face lit by the lamp.","His hand writes in the notebook, he pauses and thinks, dust floats in lamp light, slow push in."),
"2b":(1,f"{Y}, carrying a big plain cardboard box through a crowded indoor clothing market aisle, shafts of light from the roof, dust in the air.","He walks toward the camera carrying the box, people pass by blurred, handheld camera moves back."),
"2c":(0,"Extreme macro of a young man's fingers gently touching dark premium wool fabric, warm golden side light, visible weave texture.","The fingers slide slowly along the fabric, the cloth ripples, light glides across the texture."),
"2d":(0,"A single plain black leather high-top sneaker without any branding standing on a dark stone pedestal, golden rim light, thin smoke, luxury product commercial, black background.","The camera orbits slowly around the sneaker, smoke curls, golden light sweeps across the leather."),
"2e":(1,f"Night street, {Y}, stands in front of a glowing menswear shop window with mannequins in elegant dark coats, golden light on his face, his reflection in the glass.","He steps closer to the window and looks at the mannequins, golden light flickers softly, slow push in."),
"3a":(1,f"Small modest apartment room at night, open cardboard boxes and piles of folded clothes on the floor, {H}, sits on the floor among them, tired, single bulb light.","He picks up a folded garment, looks at it and lowers it with a sigh, camera slowly pushes in."),
"3b":(0,"Top close-up of a wooden table at night: an open empty leather wallet, few coins, crumpled paper, a pen, a young man's hand resting beside it, single hard lamp light, moody.","The hand pushes the few coins slowly across the table, dust floats, slow push in."),
"3c":(0,"A metal clothes rail full of unsold dark mens jackets in a dim empty room, dust particles in a cold shaft of window light, lonely atmosphere.","The hangers sway slightly, dust drifts through the light, camera tracks slowly sideways."),
"3d":(1,f"Night, {H}, sits by a rainy window with his head lowered into his hands, raindrops on glass, cold blue light, one warm lamp behind.","Rain runs down the glass, his shoulders rise and fall as he breathes, slow push in."),
"3e":(1,f"Low angle close-up of {H}, raising his head with determined eyes, half of the face lit by golden light, dark room.","He slowly lifts his head and looks straight ahead with determination, golden light grows on his face."),
"4a":(1,f"Warm evening, a small apartment room turned into a neat home clothing showroom with one clothes rail and a mirror, {H}, hangs a plain black jacket on the rail.","He hangs the jacket on the rail and smooths it with his hand, warm light, slow sideways camera move."),
"4b":(1,f"Apartment hallway, {H}, opens the front door and greets a young male customer in a winter jacket standing outside, warm light spills through the door.","The door opens wider, the customer steps in, they shake hands and smile, gentle camera push in."),
"4c":(1,f"In a small home room, a male customer tries on a plain black bomber jacket in front of a tall mirror, {H}, stands beside him adjusting the shoulder of the jacket.","The boy adjusts the jacket on the customer's shoulders, the customer turns to the mirror and smiles."),
"4d":(1,f"Cozy home room, a kind 35 year old Kazakh woman with dark tied hair in a beige sweater folds clothes together with {H}, at a table, warm golden lamp light, tender family mood.","The woman folds a sweater and smiles at the boy, he smiles back, warm light, slow push in."),
"4e":(0,"Close-up of two men's hands shaking firmly over a folded plain black sweater on a wooden table, warm golden light, home interior background blurred.","The two hands shake firmly, camera slowly pushes in, dust sparkles in the warm light."),
"5a":(1,f"Seen from behind, {Y}, stands in the doorway of a small empty unfinished retail space with bare concrete walls, a strong shaft of light from the window, dust in the air.","He steps forward into the empty room and looks around, dust swirls in the light, camera follows."),
"5b":(1,f"{H}, assembling wooden clothing shelves with a screwdriver in a small shop under renovation, tools on the floor, warm work light.","He turns the screwdriver, tightens the shelf and checks it with his hand, slow camera arc."),
"5c":(1,f"Late night, {H}, sits behind a small shop counter with bills and a calculator, rubbing his forehead, one lamp, dark shop around him.","He presses the calculator, rubs his forehead and sighs, lamp flickers slightly, slow push in."),
"5d":(1,f"Blue snowy evening, exterior of a very small clothing shop with warm golden light inside and a blank dark sign, {Y}, opens the glass door of the shop.","The shop lights glow warmer, he opens the door, snow falls, slow camera push in."),
"6a":(1,f"Fashion commercial, {M}, walks towards the camera through a dark corridor with golden light strips on both sides.","He walks confidently toward the camera, coat moving, golden lights pass by, camera tracks backward."),
"6b":(0,"Luxury product shot, a plain black hooded puffer jacket floating on an invisible mannequin, golden rim light, black background, drifting smoke, no branding.","The jacket rotates slowly, golden light sweeps over the glossy fabric, smoke drifts."),
"6c":(0,"Close-up of men's feet in plain black leather sneakers walking on wet reflective dark asphalt at night, golden reflections, water drops, no branding.","The sneakers step into a shallow puddle, water splashes in slow motion, golden reflections ripple."),
"6d":(0,"Premium menswear store interior, black walls, golden LED shelves with neatly folded dark clothes, plain hoodies on hangers, polished floor, no signs.","The camera glides smoothly forward between golden shelves, reflections move on the floor."),
"6e":(1,f"Premium dark menswear store, {M}, helps a male client put on an elegant grey coat in front of a large gold framed mirror.","He straightens the coat collar for the client, the client smiles at the mirror, smooth camera arc."),
"6f":(0,"Handsome Asian male model in a plain cream knit sweater and black trousers, dark studio, one golden spotlight, confident fashion pose, luxury editorial.","The model turns his head and adjusts his sleeve, golden light sweeps, smooth push in."),
"6g":(0,"Extreme close-up of hands zipping up a plain black jacket, golden zipper, golden side light, black background.","The hand pulls the zipper up smoothly, light glints on the metal."),
"7a":(0,"Aerial night view of a winter city with a large lit suspension bridge over a wide dark river, golden street lights, mist, epic cinematic.","Aerial camera flies slowly forward toward the glowing bridge, car lights move, mist drifts over the river."),
"7b":(0,"Aerial view at golden sunset of a small steppe railway town in Kazakhstan, train tracks shining gold leading to the horizon, vast steppe, low hills, epic cinematic.","Aerial camera flies forward along the shining railway, a train moves far away, golden light rays."),
"7c":(0,"Vast dark steppe at night seen from high above, one glowing golden road of light connecting two distant glowing golden cities, stars, symbolic, epic.","Golden light flows along the road from one city to the other, camera moves slowly forward, stars twinkle."),
"7d":(0,"Symmetrical shot of two identical luxurious menswear boutiques side by side at night, black facades, warm golden light from the windows with mannequins in dark coats, blank signs, wet reflective pavement.","Camera pushes slowly forward toward the two golden shop fronts, reflections shimmer on the wet pavement."),
"7e":(1,f"Low angle hero shot, {M}, stands in a premium black and gold menswear store with arms relaxed, proud calm look, golden backlight.","He slowly lifts his chin and looks at the camera with calm confidence, golden light rays, slow push in."),
"8a":(1,f"Seen from behind, {M}, stands on a hill above a glowing city at golden sunrise, wind moves his coat, epic sky.","Wind moves the coat, the sun rises and light grows, the camera slowly rises behind him."),
"8b":(0,"A small dark empty home room with a single clothes rail holding one plain black jacket, one golden ray of light falling on it, dust floating, nostalgic.","Dust floats in the golden ray, the jacket sways slightly, camera slowly pulls back."),
}
def _f(k,h,i,m=None): S[k]=(h,i,m or S[k][2])
_f("2c",0,"Close-up of a young man's hand resting on a stack of folded premium dark wool coats and knitwear, golden side light, elegant menswear atelier, visible fabric texture.","The hand slides slowly across the folded fabric, light glides over the texture, slow camera push in.")
_f("2d",0,"A single modern black low-top running sneaker with thick white rubber sole, sporty mesh upper, plain without branding, standing on a dark stone pedestal, golden rim light, thin smoke, luxury product commercial, black background.")
_f("2e",1,f"Rear three-quarter view of {Y}, standing on a night street close to a large glass shop window, looking at one mannequin in an elegant dark coat behind the glass, warm golden light on his face, plain wall without any sign.")
_f("4a",1,f"Medium shot of {H}, standing in the middle of a small apartment room beside a clothes rail with hoodies, both hands hanging a plain black jacket on the rail, his face clearly visible, warm evening lamp light.")
_f("4b",1,f"Two people only. {H}, stands inside an apartment doorway on the left facing camera, shaking hands with one smiling adult male customer in a brown winter jacket with a short beard on the right, warm light.","They shake hands and smile, the customer steps inside, gentle camera push in.")
_f("4c",1,f"Two people only. An adult man with a short beard wears a plain black bomber jacket and smiles, facing the camera, {H}, stands behind him adjusting the shoulders of the jacket, small home room, clothes rail in background, warm lamp light.","The young man smooths the shoulders of the jacket, the customer smiles and straightens the jacket, slow push in.")

def _m(k,m): S[k]=(S[k][0],S[k][1],m)
_m("1a","The young man looks around calmly and shifts his weight, steam drifts softly behind him, train windows glow, very slow camera push in, stable, calm.")
_m("1b","The young man stands still looking at the bridge, wind gently moves his coat, bridge lights glow, very slow camera push in, stable, calm.")
_m("1c","He breathes softly, blinks and slowly lifts his eyes upward with hope, blurred golden bokeh background, very slow camera push in, stable, calm.")
_m("5d","The young man slowly pushes the glass door open, warm shop light glows, very slow camera push in, stable, calm.")
_m("8a","Wind gently moves the coat, clouds drift, the sunrise light slowly grows, the camera slowly rises, stable, calm.")
for k,m in {
"h1":"The young man holds the jacket on the hanger toward the camera and smiles slightly, the fabric sways gently, slow camera push in.",
"2e":"The young man leans a little closer to the window and looks at the coat, blinks, slow camera push in.",
"2c":"The hand slides slowly across the folded fabric, slow camera push in.",
"2d":"The camera orbits slowly around the sneaker, thin smoke curls upward.",
"3e":"The young man slowly raises his chin and looks straight ahead with determination, blinks, slow camera push in.",
"4a":"The young man hangs the jacket on the rail and smooths it with his hand, slow sideways camera move.",
"4d":"The woman folds a sweater and smiles at the boy, he smiles back, slow camera push in.",
"4e":"The two hands shake firmly, camera slowly pushes in.",
"5a":"The young man steps forward into the empty room and looks around, dust floats in the light, camera follows slowly.",
"5c":"The young man presses the calculator, rubs his forehead and sighs, slow camera push in.",
"5d":"The young man slowly pushes the glass door open and steps out, very slow camera push in.",
"6a":"The man walks confidently toward the camera, his coat moving naturally, camera tracks backward smoothly.",
"6b":"The camera orbits slowly around the jacket, smoke drifts.",
"6d":"The camera glides smoothly forward between the shelves.",
"6f":"The model turns his head and adjusts his sleeve, smooth camera push in.",
"6g":"The hand pulls the zipper up smoothly.",
"7a":"Aerial drone camera flies slowly forward over the bridge, tiny car lights move along the roads.",
"7b":"Aerial drone camera flies slowly forward along the railway toward the horizon.",
"7c":"Aerial camera flies slowly forward along the glowing road toward the two cities, small light pulses move along the road.",
"7d":"Camera pushes slowly forward toward the two shop fronts, reflections ripple softly on the wet pavement.",
"7e":"The man slowly lifts his chin and looks at the camera with calm confidence, blinks, slow camera push in.",
"8a":"Wind gently moves the coat, clouds drift slowly, slow camera push in.",
"8b":"The jacket sways slightly on the hanger, dust floats in the light, camera slowly pulls back."}.items(): _m(k,m)
_f("1b",1,f"Seen from behind, {Y}, with a backpack, standing on a snowy river embankment beside a simple metal railing in winter dusk, wide frozen river, on the far bank a row of plain nine-storey Soviet panel apartment blocks with warm lit windows, snowflakes in the air. No bridge.")
_m("1b","The young man stands still looking across the frozen river, wind gently moves his coat, snow falls, very slow camera push in, stable, calm.")
_m("6d","The camera glides very slowly forward in an empty store interior. Nobody in the room, empty, still, clothes hang motionless.")
CALM="Relaxed natural almond-shaped eyes, soft gentle calm gaze, eyelids relaxed, even soft light on both eyes, natural brown irises, lips closed."
_f("7e",1,f"Close-up chest-up portrait of {M}, standing in a dark luxury menswear store with warm golden shelf lights blurred behind him, looking calmly slightly past the camera with a subtle warm smile. {CALM}")
_f("1c",1,f"Close-up portrait of {Y}, on a snowy city street at night, golden bokeh street lamps behind, looking ahead into the distance with quiet hope. {CALM}")
_f("6a",1,f"Waist-up shot of {M}, walking toward the camera through a dark corridor with vertical golden light lines, confident calm expression. {CALM}")
_m("7e","The man stands calmly with a steady relaxed gaze and a subtle smile, breathing softly, his eyes stay relaxed and still, very slow camera push in, stable.")
_m("1c","He breathes softly and looks calmly into the distance, his eyes stay relaxed and still, snow falls, golden bokeh, very slow camera push in, stable.")
_m("6a","The man walks slowly and confidently toward the camera with a steady calm gaze, eyes relaxed, coat moving naturally, camera tracks backward smoothly.")
_m("3e","The young man looks at the camera with a steady determined calm gaze, eyes open and relaxed, breathing softly, very slow camera push in, stable.")
_m("3d","The young man sits still by the rainy window with hands clasped, looking down calmly, eyes lowered, breathing slowly, rain runs down the glass, very slow camera push in, stable.")
