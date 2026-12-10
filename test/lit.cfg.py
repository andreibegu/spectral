import os
import shlex
import subprocess

import lit.formats

# Name of test suite
config.name = 'Pallas Spec2IR test suite'

config.test_format = lit.formats.ShTest(False)

# File-extensions to treat as tests
config.suffixes = ['.c', '.cpp', '.swift']

# Path to the test-files (i.e. this directory)
config.test_source_root = os.path.dirname(__file__)

# Path where the tests are run (We run them in the build-folder)
config.test_exec_root = os.path.join(config.spec2ir_bin_root, 'test')

# Compile IR for a stable ABI, independently of the host CPU/OS
clang = config.spectral_tools['clang']
resource = subprocess.check_output([clang, '-print-resource-dir'], text=True).strip()
headers = os.path.join(config.spectral_test_sysroot, 'usr', 'include')
flags = ['--target=x86_64-unknown-linux-gnu', '-nostdinc', '-fdebug-compilation-dir=.',
         '-isystem', os.path.join(resource, 'include'),
         '-isystem', os.path.join(headers, 'x86_64-linux-gnu'), '-isystem', headers]
config.environment['SPECTRAL_CLANG'] = shlex.join([clang] + flags + ['-std=c17'])
config.environment['SPECTRAL_CLANGXX'] = shlex.join(
    [config.spectral_tools['clang++'], '-std=c++17',
     '-isystem', os.path.join(headers, 'c++', '13'),
     '-isystem', os.path.join(headers, 'x86_64-linux-gnu', 'c++', '13')] + flags)
# Avoid C/C++ include paths inherited from a developer's shell.
for variable in ('CPATH', 'C_INCLUDE_PATH', 'CPLUS_INCLUDE_PATH'):
    config.environment.pop(variable, None)

# Substitution to refer to the not-tool
config.substitutions.append(('%not', shlex.quote(config.spectral_tools['not'])))

# Substitution to refer to the file-check tool
config.substitutions.append(('%FileCheck', shlex.quote(config.spectral_tools['FileCheck'])))

# Substitution to refer to the split-file tool
config.substitutions.append(('%split-file', shlex.quote(config.spectral_tools['split-file'])))

# Substitution to refer to the Spec2IR tool
config.substitutions.append(('%Spec2IR', 
                             shlex.quote(os.path.join(config.spec2ir_bin_root,
                             'bin', 'pallasSpec2ir'))))

# Substitution to get path of C specification library
config.substitutions.append(('%CSpecLib', 
                             shlex.quote(os.path.join(config.spec2ir_src_root, 'res/spec_libs/c'))))

# Substitution to get path of C++ specification library
config.substitutions.append(('%CppSpecLib', 
                             shlex.quote(os.path.join(config.spec2ir_src_root, 'res/spec_libs/cpp'))))

# Substitution to get path of Swift specification library
config.substitutions.append(('%SwiftSpecLib', 
                             shlex.quote(os.path.join(config.spec2ir_src_root, 'res/spec_libs/swift/PallasSpec/.build/debug/Modules'))))
