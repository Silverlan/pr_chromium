import os, sys
from urllib.parse import quote
from pathlib import Path

sys.path.insert(0, str(Path(os.path.abspath(os.path.dirname(__file__))).parent.parent.parent.parent / "build_scripts"))
from scripts.shared import *

def main():
	build_config_tp = config.build_config_tp
	deps_dir = config.deps_dir
	generator = config.generator
	chdir_mkdir(deps_dir)

	if platform == "linux":
		suffix = "linux64"
	else:
		suffix = "windows64"

	cefVer = "cef_binary_145.0.28+g51162e8+chromium-145.0.7632.160"
	cefRoot = deps_dir +"/cef"
	if not Path(cefRoot).is_dir():
		print_msg("CEF not found. Downloading...")
		tarName = "cef_binary_"+cefVer+"_" +suffix +".tar"
		http_extract("https://cef-builds.spotifycdn.com/"+quote(cefVer)+"_" +suffix +".tar.bz2",tarName,"tar.bz2")
		dir_name = cefVer+"_" +suffix
		mv(dir_name, "cef")

		if platform == "linux":
			os.chdir(cefRoot+"/Release")
			subprocess.run(["strip","--strip-unneeded","libcef.so"])
			os.chdir(deps_dir)

	if platform == "linux":
		import patch
		patchData = patch.fromfile(str(Path(__file__).resolve().parent)+"/patches/0001-fix-trivially-copyable-cef.patch")
		if patchData:
			print_msg("Patching CEF...")
			patchData.apply(1,cefRoot)

	if platform == "win32":
		# Remove /MP and /WX from CEF to avoid build errors
		unsupported_flags = ["/MP", "/WX"]
		vars_file = Path(cefRoot) /"cmake" /"cef_variables.cmake"
		lines = vars_file.read_text(encoding="utf-8").splitlines(keepends=True)

		patched_lines = []
		for line in lines:
			flag = line.split("#")[0].strip()
			if flag not in unsupported_flags:
				patched_lines.append(line)

		if len(patched_lines) != len(lines):
			print_msg("Patching CEF compiler flags for clang-cl...")
			vars_file.write_text("".join(patched_lines), encoding="utf-8")

	print_msg("Building CEF...")
	os.chdir(cefRoot)
	mkdir("build",cd=True)
	cmake_args = ["-DCMAKE_BUILD_TYPE=Release"]
	if platform == "win32":
		cmake_args += ["-DCMAKE_C_COMPILER=clang-cl", "-DCMAKE_CXX_COMPILER=clang-cl"]
	cmake_configure("..",generator,cmake_args)
	cmake_build("Release",["libcef_dll_wrapper"])

	copy_prebuilt_binaries(cefRoot +"/Release", "cef")
	copy_prebuilt_binaries(cefRoot +"/build/libcef_dll_wrapper/Release", "cef")
	copy_prebuilt_directory(cefRoot +"/include", dest_dir=get_library_root_dir("cef") +"/include/include/")
	copy_prebuilt_directory(cefRoot +"/Release/", dest_dir=get_library_root_dir("cef") +"/Resources/")
	copy_prebuilt_directory(cefRoot +"/Resources/", dest_dir=get_library_root_dir("cef") +"/Resources/")
	
	return {
		"buildDir": cefRoot
	}


if __name__ == "__main__":
	main()
