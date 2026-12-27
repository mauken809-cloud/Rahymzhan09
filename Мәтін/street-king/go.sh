for k in 0 1 2 3; do echo "file seg$k.mp4"; done > l.txt
O="/home/user/Rahymzhan09/Дайын/street-king_v1.mp4"
ffmpeg -v error -y -f concat -i l.txt -i mix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -t 17 -movflags +faststart "$O"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,r_frame_rate:format=duration,size -of default=nw=1 "$O"
ffmpeg -v error -y -i "$O" -vf "fps=2,scale=200:-2,tile=9x4" -frames:v 1 fin.jpg; echo DONE
