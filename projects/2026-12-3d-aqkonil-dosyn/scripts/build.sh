set -e
cd /tmp/claude-0/s/458475721195/scratchpad; . venv/bin/activate
python code/lama.py all; python -u code/keys.py run 5 >> keys.log 2>&1; python -u code/post.py up > up.log 2>&1
mkdir -p seg; p=(); i=0
for r in "1 320" "321 640" "641 960" "961 1275"; do python code/asm.py $r seg/$i.mp4 & p+=($!); i=$((i+1)); done
for x in ${p[@]}; do wait $x; done
printf "file '0.mp4'\nfile '1.mp4'\nfile '2.mp4'\nfile '3.mp4'\n" > seg/l.txt
ffmpeg -v error -y -f concat -i seg/l.txt -i /root/.claude/uploads/*/ece22814*.mp4 -map 0:v -map 1:a -c copy -movflags +faststart out.mp4; ls -la out.mp4
