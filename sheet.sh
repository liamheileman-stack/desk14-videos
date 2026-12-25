# usage: sheet.sh ep t1,t2,...  -> build/<ep>_s.png
rm -rf build/$1.d; mkdir -p build/$1.d
sed "s#path:\`build/s_#path:\`build/$1.d/s_#" render.js > .sheet_$1.js; node .sheet_$1.js $1 $2; rm .sheet_$1.js
i=0; for t in ${2//,/ }; do mv build/$1.d/s_$t.png build/$1.d/$(printf %02d $i).png; i=$((i+1)); done
ffmpeg -y -loglevel error -i build/$1.d/%02d.png -vf "scale=300:-1,tile=6x2" -frames:v 1 build/$1_s.png
