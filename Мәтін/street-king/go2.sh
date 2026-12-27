for k in 0 1 2 3; do python3 part2.py $k & done; wait
for k in 0 1 2 3; do echo "file w$k.mp4"; done > l2.txt
O="/home/user/Rahymzhan09/Дайын/street-king_v2.mp4"
ffmpeg -v error -y -f concat -i l2.txt -i mix2.wav -af "loudnorm=I=-14:TP=-1.5" -ar 48000 -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -t 20 -movflags +faststart "$O"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames:format=duration,size -of default=nw=1 "$O"
ffmpeg -hide_banner -i "$O" -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"
ffmpeg -v error -y -i "$O" -vf "fps=2,scale=190:-2,tile=10x4" -frames:v 1 fin2.jpg; echo DONE
