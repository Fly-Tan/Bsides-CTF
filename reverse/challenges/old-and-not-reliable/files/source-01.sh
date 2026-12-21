tar -xJf old-not-reliable.tar.xz -C extracted/
cd extracted
cat var/log/thumbnail-worker.log
cat opt/imgsvc/share/README.libarray
file opt/imgsvc/bin/thumbnail-worker var/crash/thumbnail-worker.core
