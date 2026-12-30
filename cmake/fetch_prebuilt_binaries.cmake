include("${CMAKE_SOURCE_DIR}/cmake/install_helper.cmake")

set(version "2026-07-03")
set(base_url "https://github.com/Silverlan/pr_chromium_wrapper/releases/download")
set(chromium_wrapper_toolset)
set(chromium_wrapper_toolset_sha256 "0a1a85971fdda5ac29cb6a793d4738d44ff3578f9173fe895179dbad3a7b2e3c")

if(WIN32)
    set(chromium_wrapper_toolset "msvc")
endif()

pr_fetch_prebuilt_binaries("${PRAGMA_DEPS_DIR}/chromium_wrapper" "${base_url}" "${version}" TOOLSET ${chromium_wrapper_toolset} SHA256 ${chromium_wrapper_toolset_sha256})
