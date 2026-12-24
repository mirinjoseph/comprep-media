d=$1; f=$2; ffprobe -v error -select_streams v -count_packets -show_entries stream=width,height,nb_read_packets,r_frame_rate:format=duration -of csv=p=0 $f
ffmpeg -nostdin -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I:|Peak:)" 
ffmpeg -nostdin -i $f -vf "blackdetect=d=0.05:pic_th=0.98,freezedetect=n=-60dB:d=0.5" -an -f null - 2>&1 | grep -E "black_start|freeze_(start|dur)" | sed 's/.*\] //'
ffmpeg -nostdin -v error -y -i $f -vn -ac 1 $d/f.wav; curl -sf https://api.elevenlabs.io/v1/speech-to-text -H 'xi-api-key: dummy' -F model_id=scribe_v1 -F file=@$d/f.wav | python3 -c "
import json,sys; w=[x for x in json.load(sys.stdin)['words'] if x['type']=='word']; print(' '.join(x['text'] for x in w)); print('longest pause',round(max(b['start']-a['end'] for a,b in zip(w,w[1:])),2))"
