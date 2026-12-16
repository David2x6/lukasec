# Prefer Ubuntu's system binaries. In particular, Wireshark grants capture
# permissions only to the packaged /usr/bin/dumpcap.
export PATH="/usr/bin:/usr/sbin:$PATH"
export OMP_NUM_THREADS=6 MKL_NUM_THREADS=6
# Torch 2.9 uses the standard DLPack interface here. Skip optional C++ builds at startup.
export TVM_FFI_DISABLE_TORCH_C_DLPACK=1
