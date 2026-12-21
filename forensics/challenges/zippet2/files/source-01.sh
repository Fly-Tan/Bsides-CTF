unzip -o Zippet2.zip -d work
file work/data.bin
# work/data.bin: data
strings -a -n 5 work/data.bin | head
