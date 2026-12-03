include("${CMAKE_CURRENT_LIST_DIR}/rule.cmake")
include("${CMAKE_CURRENT_LIST_DIR}/file.cmake")

set(bootloader_default_library_list )

set(OUTPUT_SUFFIX hex)
# Handle files with suffix (s|as|asm|AS|ASM|As|aS|Asm), for group default-XC8
if(bootloader_default_default_XC8_FILE_TYPE_assemble)
add_library(bootloader_default_default_XC8_assemble OBJECT ${bootloader_default_default_XC8_FILE_TYPE_assemble})
    bootloader_default_default_XC8_assemble_rule(bootloader_default_default_XC8_assemble)
    list(APPEND bootloader_default_library_list "$<TARGET_OBJECTS:bootloader_default_default_XC8_assemble>")

endif()

# Handle files with suffix S, for group default-XC8
if(bootloader_default_default_XC8_FILE_TYPE_assemblePreprocess)
add_library(bootloader_default_default_XC8_assemblePreprocess OBJECT ${bootloader_default_default_XC8_FILE_TYPE_assemblePreprocess})
    bootloader_default_default_XC8_assemblePreprocess_rule(bootloader_default_default_XC8_assemblePreprocess)
    list(APPEND bootloader_default_library_list "$<TARGET_OBJECTS:bootloader_default_default_XC8_assemblePreprocess>")

endif()

# Handle files with suffix [cC], for group default-XC8
if(bootloader_default_default_XC8_FILE_TYPE_compile)
add_library(bootloader_default_default_XC8_compile OBJECT ${bootloader_default_default_XC8_FILE_TYPE_compile})
    bootloader_default_default_XC8_compile_rule(bootloader_default_default_XC8_compile)
    list(APPEND bootloader_default_library_list "$<TARGET_OBJECTS:bootloader_default_default_XC8_compile>")

endif()


# Main target for this project
add_executable(bootloader_default_image_tRIcozd6 ${bootloader_default_library_list})

set_target_properties(bootloader_default_image_tRIcozd6 PROPERTIES
    OUTPUT_NAME "default-production"
    SUFFIX ".elf"
    ADDITIONAL_CLEAN_FILES "${output_extensions}"
    RUNTIME_OUTPUT_DIRECTORY "${bootloader_default_output_dir}")
target_link_libraries(bootloader_default_image_tRIcozd6 PRIVATE ${bootloader_default_default_XC8_FILE_TYPE_link})
# Add the link options from the rule file.
bootloader_default_link_rule( bootloader_default_image_tRIcozd6)



