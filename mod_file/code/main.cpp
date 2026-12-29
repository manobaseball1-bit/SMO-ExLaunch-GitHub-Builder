#include "lib.hpp"
#include "nn/fs.hpp"

#include "compiled_yaml_files.hpp"

namespace {

// Keep preloading independent of any user-provided exl_main.
__attribute__((constructor)) void read_compiled_yaml_files() {
    u8 buffer[0x4000];

    for (std::size_t i = 0; i < yaml_preload::file_count; ++i) {
        const char* path = yaml_preload::files[i];
        nn::fs::FileHandle file{};
        Result result = nn::fs::OpenFile(&file, path, nn::fs::OpenMode_Read);
        if (result != 0) {
            Logging.Log("Prelecture BYML impossible, ouverture echouee : %s (0x%08x)", path, result);
            continue;
        }

        long size = 0;
        result = nn::fs::GetFileSize(&size, file);
        if (result != 0 || size < 0) {
            nn::fs::CloseFile(file);
            Logging.Log("Prelecture BYML impossible, taille invalide : %s (0x%08x)", path, result);
            continue;
        }

        for (long offset = 0; offset < size;) {
            const ulong remaining = static_cast<ulong>(size - offset);
            const ulong chunk = remaining < sizeof(buffer) ? remaining : sizeof(buffer);
            result = nn::fs::ReadFile(file, offset, buffer, chunk);
            if (result != 0) {
                Logging.Log("Prelecture BYML impossible, lecture echouee : %s (0x%08x)", path, result);
                break;
            }
            offset += static_cast<long>(chunk);
        }

        nn::fs::CloseFile(file);
    }
}

}

extern "C" __attribute__((weak)) void exl_main(void*, void*) {}

extern "C" __attribute__((weak, noreturn)) void exl_exception_entry() {
    EXL_ABORT("Erreur ExLaunch");
}
