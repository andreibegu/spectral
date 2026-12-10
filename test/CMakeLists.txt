# Use tools from the LLVM installation selected for the build
find_program(SPECTRAL_CLANG NAMES clang-17 clang
             HINTS "${LLVM_TOOLS_BINARY_DIR}" REQUIRED)
find_program(SPECTRAL_CLANGXX NAMES clang++-17 clang++
             HINTS "${LLVM_TOOLS_BINARY_DIR}" REQUIRED)
find_program(SPECTRAL_FILECHECK NAMES FileCheck-17 FileCheck
             HINTS "${LLVM_TOOLS_BINARY_DIR}" REQUIRED)
find_program(SPECTRAL_NOT NAMES not-17 not
             HINTS "${LLVM_TOOLS_BINARY_DIR}" REQUIRED)
find_program(SPECTRAL_SPLIT_FILE NAMES split-file-17 split-file
             HINTS "${LLVM_TOOLS_BINARY_DIR}" REQUIRED)

# Fix Ubuntu 24.04 headers for the x86_64 Linux test target
set(SPECTRAL_TEST_SYSROOT "${CMAKE_CURRENT_BINARY_DIR}/sysroot" CACHE PATH "Test sysroot")
if(NOT EXISTS "${SPECTRAL_TEST_SYSROOT}/usr/include/c++/13/vector")
    function(spectral_test_headers package)
        get_filename_component(name "${package}" NAME)
        set(archive "${CMAKE_CURRENT_BINARY_DIR}/${name}")
        file(DOWNLOAD "https://archive.ubuntu.com/ubuntu/${package}" "${archive}"
             TLS_VERIFY ON)
        file(ARCHIVE_EXTRACT INPUT "${archive}" DESTINATION "${archive}.unpacked")
        file(ARCHIVE_EXTRACT INPUT "${archive}.unpacked/data.tar.zst"
             DESTINATION "${SPECTRAL_TEST_SYSROOT}")
    endfunction()
    spectral_test_headers(pool/main/g/glibc/libc6-dev_2.39-0ubuntu8_amd64.deb)
    spectral_test_headers(pool/main/l/linux/linux-libc-dev_6.8.0-31.31_amd64.deb)
    spectral_test_headers(pool/main/g/gcc-13/libstdc++-13-dev_13.2.0-23ubuntu4_amd64.deb)
endif()
configure_file(lit.site.cfg.py.in lit.site.cfg.py @ONLY)

# Path where the venv for lit will be created 
set(LIT_VENV_PATH "${CMAKE_CURRENT_BINARY_DIR}/litEnv")

# In newer ubuntu versions, the lit-package cannot be directly installed into 
# the default python installation. This command creates a venv in the 
# build-directory, and installs lit in it.
add_custom_target(makeLitVenv
        COMMAND python3 -m venv "${LIT_VENV_PATH}"
        COMMAND "${LIT_VENV_PATH}/bin/pip3" install lit==18.1.8
)


# Because the current implementation of the compiler-driver uses the same 
# file-names when compiling the wrapper-functions, using more than one worker
# causes race-conditions. 
add_custom_target(checkV
        # Run lit
        COMMAND "${LIT_VENV_PATH}/bin/lit" --workers=1 "${CMAKE_CURRENT_BINARY_DIR}" -v
        DEPENDS pallasSpec2ir
)

add_custom_target(check
        COMMAND lit --workers=1 "${CMAKE_CURRENT_BINARY_DIR}" -v
        DEPENDS pallasSpec2ir
)