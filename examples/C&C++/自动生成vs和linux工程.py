import os 
import os.path 
import shutil 
import time,  datetime
from zipfile import *
import zipfile 
import shutil

def zip_dir(dirname,zipfilename):
    filelist = []
    if os.path.isfile(dirname):
        filelist.append(dirname)
    else :
        for root, dirs, files in os.walk(dirname):
            for name in files:
                filelist.append(os.path.join(root, name)) 
    zf = zipfile.ZipFile(zipfilename, "w", zipfile.zlib.DEFLATED)
    for tar in filelist:
        arcname = tar[len(dirname)-len(zipfilename)+4:]
        zf.write(tar,arcname)
    zf.close()

# 将目录的文件复制到指定目录
def copy_all_file(src_dir, dst_dir):
    """
    复制src_dir目录下的所有内容到dst_dir目录
    :param src_dir: 源文件目录
    :param dst_dir: 目标目录
    :return:
    """
    if not os.path.exists(dst_dir):
        os.makedirs(dst_dir)
    if os.path.exists(src_dir):
        for file in os.listdir(src_dir):
            file_path = os.path.join(src_dir, file)
            dst_path = os.path.join(dst_dir, file)
            if os.path.isfile(os.path.join(src_dir, file)):
                shutil.copy2(file_path, dst_path)   #这里使用的coyp2()，不会改变文件原有的信息
            else:
                copy_all_file(file_path, dst_path)
                print("存在多级文件夹，正在复制。")

def remove_linux_dir ():
    for root, dirs, files in os.walk(os.getcwd(), topdown=False):
        if (not("vs2010" in root))and(not("linux" in root))and(not("source" in root))and("USB2XXX" in root):
            if 'vs2010' in dirs:
                print(root)
                linux_path=root+'\linux'
                if os.path.exists(linux_path):
                    shutil.rmtree(linux_path)

def make_linux_dir ():
    for root, dirs, files in os.walk(os.getcwd(), topdown=False):
        if (not("msvc" in root))and(not("linux" in root))and(not("source" in root)):
            if 'source' in dirs:
                print(root)
                linux_path=root+'\linux'
                if os.path.exists(linux_path):
                    shutil.rmtree(linux_path)
                #os.mkdir(linux_path)
                print('linux_path='+linux_path)
                #project_dir = os.path.join(linux_path,os.path.split(root)[1])
                #print(project_dir)
                shutil.copytree(os.path.join(os.getcwd(),'LinuxPublicFiles'),linux_path)

def make_msvc_dir ():
    for root, dirs, files in os.walk(os.getcwd(), topdown=False):
        if (not("msvc" in root))and(not("linux" in root))and(not("source" in root)):
            if 'source' in dirs:
                print(root)
                msvc_path=root+'\msvc'
                source_dir=root+'\source'
                if os.path.exists(msvc_path):
                    shutil.rmtree(msvc_path)
                os.mkdir(msvc_path)
                print('msvc_path='+msvc_path)
                project_name = os.path.split(root)[1]
                print('project_name='+project_name)
                make_sln_file(msvc_path,os.path.join(os.getcwd(),'MsvcPublicFiles\demo.sln'),project_name)
                make_proj_file(msvc_path,source_dir,os.path.join(os.getcwd(),'MsvcPublicFiles\demo.vcxproj'),project_name)
                #shutil.copytree(os.path.join(os.getcwd(),'MsvcPublicFiles'),msvc_path)

def make_sln_file(root_dir,demo_file,project_name):
    print('root_dir='+root_dir)
    print('project_name='+project_name)
    print('demo_file='+demo_file)
    if os.path.exists(demo_file):
        demo_sln_file = open(demo_file,mode='r')
        demo_sln_file_str = demo_sln_file.read()
        #print('demo_sln_file_str='+demo_sln_file_str)
        demo_sln_file.close()
        demo_sln_file_str = demo_sln_file_str.replace('demo_name',project_name)
        #print('demo_sln_file_str='+demo_sln_file_str)
        sln_file = open(root_dir+'\\'+project_name+'.sln',mode='w')
        sln_file.write(demo_sln_file_str)
        sln_file.close()

def make_proj_file(root_dir,source_dir,demo_file,project_name):
    if os.path.exists(demo_file):
        demo_proj_file = open(demo_file,mode='r')
        demo_proj_file_str = demo_proj_file.read()
        #print('demo_sln_file_str='+demo_sln_file_str)
        demo_proj_file.close()
        demo_proj_file_str = demo_proj_file_str.replace('project_name_string',project_name)
        #print('demo_sln_file_str='+demo_sln_file_str)
        header_file_list = ''
        source_file_list = ''
        for root, dirs, files in os.walk(source_dir, topdown=False):
            print(files)
            for mfile in files:
                if mfile.endswith('h'):
                    header_file_list += '<ClInclude Include="..\source\{}" />\r\n    '.format(mfile)
                elif mfile.endswith('c') or mfile.endswith('cpp'):
                    source_file_list += '<ClCompile Include="..\source\{}" />\r\n    '.format(mfile)
        #print('header_file_list='+header_file_list)
        #print('source_file_list='+source_file_list)
        demo_proj_file_str = demo_proj_file_str.replace('header_file_str',header_file_list)
        demo_proj_file_str = demo_proj_file_str.replace('source_file_str',source_file_list)
        proj_file = open(root_dir+'\\'+project_name+'.vcxproj',mode='w')
        proj_file.write(demo_proj_file_str)
        proj_file.close()

def update_windows_libs ():
    for root, dirs, files in os.walk(os.getcwd(), topdown=False):
        if 'msvc' in root:
            print('root = '+root)
            copy_all_file('E:\\Projects\\usb2can_lin_pwm_example\\sdk\\libs\\windows\\x86_32',root)
'''
            file_type = ['.vcxproj']
            file_path = root
            file_path_vec = [os.path.join(file_path,imgpath) for imgpath in os.listdir(file_path) if os.path.splitext(imgpath)[1] in file_type]
            if len(file_path_vec) > 0:
                print(root)
                libs_dir = os.path.join(root,'libs')
                if os.path.exists(libs_dir):
                    shutil.rmtree(libs_dir)
                shutil.copytree(os.path.join(os.path.join(os.getcwd(),'LinuxGccPublicFiles'),'libs'),os.path.join(root,'libs'))
'''
'''
            for name in files:
                if name.endswith(".dll") or name.endswith(".lib"):
                    os.remove(os.path.join(root, name))
                    print ("Delete File: " + os.path.join(root, name))
'''
# copy USB2XXX.dll to project directory
def copyFile(srcPath,rootDir):  
	if os.path.exists(srcPath):
		obj = listDir(rootDir)
		if None != obj:
			shutil.copy(srcPath,obj)  
# list all directory
def listDir(rootDir):
    filelist=os.listdir(rootDir) 
    for f in filelist:
        file = os.path.join( rootDir, f ) 
        if os.path.isdir(file):
            dllDirList = os.listdir(file)
            print(dllDirList)
            if 'usb_device.h' in dllDirList:
                return file

# remove all file exception excList
def removeFiles(rootDir,excList):
    filelist=os.listdir(rootDir) 
    for f in filelist:
        file = os.path.join( rootDir, f ) 
        if os.path.isfile(file) and not f in excList: 
            os.remove(file)  
            print (file+" removed!") 
        elif os.path.isdir(file):
            removeFiles(file,excList)
# remove directory
def removeDirs(rootDir):
    filelist=os.listdir(rootDir)  
    for f in filelist:  
        file = os.path.join( rootDir, f )
        if os.path.isdir(file):  
            shutil.rmtree(file,True)  
            print ("dir "+file+" removed!") 
    os.rmdir(rootDir)

def cleanProject():  
    for root, dirs, files in os.walk(os.getcwd(), topdown=False):
        for name in files:# Remove .sdf file
            if '.sdf' in name:
                os.remove(os.path.join(root, name))
            if '.suo' in name:
                os.remove(os.path.join(root, name))
            if '.cmd' in name:
                os.remove(os.path.join(root, name))
            if '.vcxproj.filters' in name:
                os.remove(os.path.join(root, name))
            if '.vcxproj.user' in name:
                os.remove(os.path.join(root, name))
        for name in dirs:# Remove buil directory
            if name == 'Debug' or name == 'ipch'or name == 'Release' or name == 'raspberrypi' or name =='.vs' or name == 'x64':
                removeFiles(os.path.join(root, name),())
                removeDirs(os.path.join(root, name))

def list_all_files(rootdir):
    import os
    _files = []
    list = os.listdir(rootdir)
    for i in range(0,len(list)):
           path = os.path.join(rootdir,list[i])
           if os.path.isdir(path):
              _files.extend(list_all_files(path))
           if os.path.isfile(path):
              _files.append(path)
    return _files

def update_header_files():
    raw_header_file_path = 'E:\\Projects\\USB2XXX\\trunk\\USB2XXX\\USB2XXX\\source'
    headerFileList = [item for item in filter(lambda file: file.endswith('.h'),list_all_files(raw_header_file_path))]
    #print(headerFileList)
    header_file_path = '..\\..\\sdk\\api\\C&C++'
    used_header_file_list = [item for item in filter(lambda file: file.endswith('.h'),os.listdir(header_file_path))]
    for root, dirs, files in os.walk(header_file_path, topdown=False):
        for name in files:
            for all_name in headerFileList:
                if name == os.path.split(all_name)[1]:
                    #print(name)
                    shutil.copy(all_name,os.path.join(root, name))
    #print(headerFileList)
    for root, dirs, files in os.walk(os.getcwd(), topdown=False):
        for name in files:
            if name in used_header_file_list:
                shutil.copy(os.path.join(header_file_path, name),os.path.join(root, name))
if __name__ == '__main__':
    cleanProject()
    make_linux_dir()
    make_msvc_dir()
    update_windows_libs()
    update_header_files()
