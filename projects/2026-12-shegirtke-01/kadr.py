"""Кадры FLUX.2 klein 4B (Apache 2.0) на процессоре. python3 kadr.py ПАПКА [имя ...]"""
import sys, os, time, gc, torch
from PIL import Image
from diffusers import Flux2KleinPipeline
R="black-forest-labs/FLUX.2-klein-4B"; out=sys.argv[1]; os.makedirs(out,exist_ok=True)
LOOK=" Photorealistic cinematic film still, live-action movie creature design, shallow depth of field, moody practical light, detailed insect skin texture, comedic tone. No text, no watermark."
A="an anthropomorphic GRASSHOPPER INSECT (locust) character standing upright like a man: real grasshopper insect head with smooth green chitin armor plates, rounded blunt insect face with vertical flat forehead, enormous bulging amber eyes with dark pupils on the sides of the head, small mandibles and palps around an expressive mouth, two segmented antennae, folded long wings on his back, segmented green insect arms with hands; grumpy and pot-bellied, wearing a white-and-blue striped sleeveless undershirt and grey sweatpants"
B="an anthropomorphic GRASSHOPPER INSECT (locust) character standing upright like a man: real grasshopper insect head with smooth bright lime-green chitin armor plates, narrow blunt insect face, enormous round bulging pale-yellow eyes with small black pupils, sad funny look, small mandibles and palps around an expressive mouth, two very long thin segmented antennae, folded long wings on his back, very skinny segmented green insect arms with hands; wearing a stretched worn-out brown knitted sweater with holes and old trousers"
S={
"A":([], f"Full body character portrait of {A}. Standing in a dim old Soviet apartment kitchen."),
"B":([], f"Full body character portrait of {B}. Standing in a dim old Soviet apartment kitchen."),
"B2":(["B"], "The same green grasshopper man from the image, same face, now stylishly dressed in a premium black puffer jacket, black hoodie, black trousers, clean white sneakers and black sunglasses, confident pose, full body, on a night city street with golden light. The clothes have no logos."),
"1":(["A","B"], "Wide shot in a small dim old apartment kitchen at evening: the chubby grasshopper in the striped undershirt from image 1 sits at the table with a cup of tea, the skinny grasshopper in the holey brown sweater from image 2 stands next to him holding an empty bread bag upside down, sad."),
"2":(["A"], "Medium close-up of the same grasshopper in the striped undershirt sitting at the kitchen table, sternly holding out a few banknotes toward the camera, raising one finger as a warning, mouth open speaking."),
"3":(["B"], "Medium shot at night in winter snow: the same skinny grasshopper in the holey brown sweater stands on the street, bathed in golden light of a luxurious menswear shop window on the left with black jackets on mannequins, his mouth open in awe, eyes wide, holding banknotes in his hand. The shop has a blank black sign."),
"3b":(["3"], "Same image, same grasshopper, same street and snow, but the shop window now displays thick black quilted puffer winter jackets with hoods on the mannequins instead of suits. The large black hanging sign above him now shows bright glowing gold capital letters that read \"STREET.KING\". No other letters."),
"3cb":(["3b","B"], "Same as image 1: same street, same glowing STREET.KING sign, same jackets in the window, same pose. But the grasshopper wears the brown knitted sweater with holes from image 2 instead of the black jacket."),
"7cb":(["7b"], "Same image, same characters, same street, but the blue object is gone; the raised hand of the grasshopper in the striped shirt holds a long wooden rolling pin for dough like a club."),
"8cb":(["8b"], "Same image, same two grasshoppers, same clothes, same black STREET.KING bag, but the blue object is gone; the left grasshopper holds a wooden rolling pin for dough in his hand instead."),
"4b":(["4"], "Same image, same grasshopper in black puffer jacket and sunglasses in the doorway, but his face and jacket are better lit from the front, and he carries a black paper shopping bag in his hand with gold capital letters that read \"STREET.KING\". No other letters."),
"7b":(["7"], "Same image, same characters, same street, but the yellow object in the raised hand is replaced with one ordinary blue rubber flip-flop slipper with a strap, held by its heel. The grasshopper in sunglasses runs ahead looking back scared, mouth open."),
"8b":(["8"], "Same image, same two grasshoppers and clothes, but the left one wears white sneakers on his feet and holds one blue rubber flip-flop slipper instead of the brown object, and the one with sunglasses holds a black paper shopping bag with gold capital letters that read \"STREET.KING\". No other letters."),
"4":(["B2"], "Low angle hero shot: the same grasshopper in black puffer jacket and sunglasses walks in confidently through the doorway of a dim old apartment kitchen, golden backlight and light haze behind him, full body."),
"5":(["A"], "Extreme close-up of the same grasshopper in the striped undershirt, shocked and furious, eyes bulging wide, mouth wide open shouting, in the dim kitchen."),
"6":(["B2"], "Close-up of the same grasshopper in the black puffer jacket and hoodie, lowering his black sunglasses with one hand, smug smile, speaking to the camera, dim old kitchen background."),
"7":(["A","B2"], "Night winter street with snow, dynamic motion: the grasshopper in the striped undershirt from image 1 runs with a raised rubber house slipper in his hand, angrily chasing the grasshopper in the black puffer jacket from image 2 who runs away in front, both full body, running toward the camera."),
"8":(["A","B2"], "Two grasshoppers stand side by side on a night city street in golden light, heroic pose, facing the camera: the chubby one from image 1 now wears a stylish black winter jacket and dark trousers and still holds a rubber house slipper, the one from image 2 wears the black puffer jacket and sunglasses. Clothes have no logos."),
}
todo=sys.argv[2:] or list(S)
torch.set_num_threads(4)
def P(s): return S[s][1]+(LOOK.replace(" No text, no watermark.","") if s.endswith("b") else LOOK)
t=time.time()
emb={}
need=[s for s in todo if not os.path.exists(f"{out}/{s}.pt")]
if need:
    p=Flux2KleinPipeline.from_pretrained(R,transformer=None,vae=None,torch_dtype=torch.bfloat16)
    with torch.no_grad():
        for s in need: torch.save(p.encode_prompt(prompt=P(s),device="cpu")[0],f"{out}/{s}.pt")
    del p; gc.collect(); print("текст",round(time.time()-t),flush=True)
p=Flux2KleinPipeline.from_pretrained(R,text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16)
for s in todo:
    t=time.time()
    ref=[Image.open(f"{out}/{r}.png").convert("RGB") for r in S[s][0]]
    im=p(image=ref or None,prompt_embeds=torch.load(f"{out}/{s}.pt"),width=576,height=1024,num_inference_steps=4,guidance_scale=1.0,
         generator=torch.Generator().manual_seed(int(os.environ.get("SEED",7)))).images[0]
    im.save(f"{out}/{s}.png"); print(s,round(time.time()-t),flush=True)
