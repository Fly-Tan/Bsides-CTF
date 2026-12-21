python3 -c "import ast; ast.parse(open('polyglot_payload.txt').read()); print('python ok')"
ruby -c polyglot_payload.txt
bash -n polyglot_payload.txt
# Pour Node, copier en .js car --check refuse une extension inconnue :
cp polyglot_payload.txt /tmp/p.js && node --check /tmp/p.js
