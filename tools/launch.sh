cd "D:/3ds/아이카츠_마이넘버원스테이지/_work"
powershell -NoProfile -Command "Start-Process -WindowStyle Minimized -FilePath 'tools\azahar\azahar-windows-msvc-2127.0.1\azahar.exe' -ArgumentList '\"${1:-D:\3ds\아이카츠_마이넘버원스테이지\Aikatsu! My No.1 Stage! (Korean).3ds}\"' "
sleep 8
python -c "import ctypes,sys;sys.path.insert(0,'scripts');import emu;ctypes.windll.user32.ShowWindow(emu.find_main(),4)"
