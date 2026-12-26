import zipfile, time
z=zipfile.ZipFile(r'D:\work\lsy\tea_shoot\tea_shoot_for_server.zip')
print('files',len(z.namelist()))
t=time.time()
z.extractall(r'D:\work\lsy\tea_shoot')
print('done',time.time()-t)
