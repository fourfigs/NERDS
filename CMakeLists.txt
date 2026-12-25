cmake_minimum_required(VERSION 3.5)

# Read authoritative firmware version from VERSION file.
file(STRINGS "${CMAKE_SOURCE_DIR}/VERSION" FIGLICIOUS_VERSION_STRING)

# Make VERSION a CMake configure dependency so editing it triggers reconfiguration.
set_directory_properties(PROPERTIES CONFIGURE_DEPENDS "${CMAKE_SOURCE_DIR}/VERSION")

# Enforce compile-time hardware/processor compatibility.
# Prevents incompatible IDF_TARGET / board profile combinations.
if(IDF_TARGET STREQUAL "esp32")
    set(FIGLICIOUS_BOARD "cyd2usb")
    add_compile_definitions(FIGLICIOUS_BOARD_CYD2USB=1)
elseif(IDF_TARGET STREQUAL "esp32c5")
    set(FIGLICIOUS_BOARD "c5_35tft")
    add_compile_definitions(FIGLICIOUS_BOARD_C5_35TFT=1)
else()
    message(FATAL_ERROR
        "Unsupported IDF_TARGET: '${IDF_TARGET}'. "
        "Supported targets: esp32 (board: cyd2usb), esp32c5 (board: c5_35tft)."
    )
endif()

message(STATUS "FigLicious N.E.R.D.S. version ${FIGLICIOUS_VERSION_STRING}")
message(STATUS "Target: ${IDF_TARGET} (board: ${FIGLICIOUS_BOARD})")

# Validate semantic version format (SemVer 2.0.0):
# MAJOR.MINOR.PATCH or MAJOR.MINOR.PATCH-dev.N|-alpha.N|-beta.N|-rc.N
# No leading zeros in numeric identifiers (e.g., 01.1.0, 0.01.0, 0.1.00 are invalid).
string(REGEX MATCH "^[0-9]+\\.[0-9]+\\.[0-9]+(-(dev|alpha|beta|rc)\\.[0-9]+)?$"
       _version_valid "${FIGLICIOUS_VERSION_STRING}")
if(NOT _version_valid)
    message(FATAL_ERROR
        "Invalid firmware version in VERSION file: '${FIGLICIOUS_VERSION_STRING}'. "
        "Expected SemVer 2.0.0 format: MAJOR.MINOR.PATCH[-dev.N|-alpha.N|-beta.N|-rc.N]. "
        "No leading zeros in numeric identifiers."
    )
endif()

# Reject leading zeros in version components (e.g., 01.1.0, 0.01.0, 0.1.00, 0.1.0-dev.01)
string(REGEX MATCH "(^|\\.)0[0-9]" _leading_zero "${FIGLICIOUS_VERSION_STRING}")
if(_leading_zero)
    message(FATAL_ERROR
        "Firmware version '${FIGLICIOUS_VERSION_STRING}' contains leading zeros. "
        "SemVer 2.0.0 prohibits leading zeros in numeric identifiers."
    )
endif()

# Reject excessively long version values (ESP-IDF app descriptor field limit).
# ESP-IDF application descriptor contains: char version[32];
# Maximum permitted firmware version length: 31 ASCII characters.
string(LENGTH "${FIGLICIOUS_VERSION_STRING}" _version_len)
if(_version_len GREATER 31)
    message(FATAL_ERROR
        "Firmware version '${FIGLICIOUS_VERSION_STRING}' exceeds 31 characters. "
        "ESP-IDF application descriptor field limit is 31 bytes (char version[32])."
    )
endif()

# Set PROJECT_VER before ESP-IDF project initialization so the native
# application descriptor uses the authoritative VERSION file.
# This prevents fallback to git describe or any independent version source.
set(PROJECT_VER "${FIGLICIOUS_VERSION_STRING}")

# Compile-time definitions available to all components.
# Must be set before include(project.cmake) so ESP-IDF component targets
# inherit them. FIGLICIOUS_VERSION_STRING is quoted — used as a C string
# literal in ESP_LOGI calls. FIGLICIOUS_BOARD_* are integer macros for
# compile-time board selection.
add_compile_definitions(
    FIGLICIOUS_VERSION_STRING="${FIGLICIOUS_VERSION_STRING}"
)

include($ENV{IDF_PATH}/tools/cmake/project.cmake)

project(FigLicious)