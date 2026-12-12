cmake_minimum_required(VERSION 3.16)
project(mavernix-apps VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)
# A program that copies some of Qt's data into itself (a "copy relocation", what
# the linker does for plain code that reads a Qt variable such as
# QSpinBox::staticMetaObject) is refused by a newer Qt that marks that data as
# not copyable: built on Fedora 44 (Qt 6.11), it would not start on Qt 6.12.
# So: position-independent executables, and every access to Qt's data through
# the GOT.
include(CheckPIESupported)
check_pie_supported()
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
include(CheckCXXCompilerFlag)
check_cxx_compiler_flag(-mno-direct-extern-access HAVE_NO_DIRECT_EXTERN_ACCESS)
if(HAVE_NO_DIRECT_EXTERN_ACCESS)
    add_compile_options(-mno-direct-extern-access)
endif()

# The top-bar menu and "Hide Others" reach Wayland through Qt's private headers.
# A program that uses them only runs on the exact Qt it was built with, so
# bundles for the App Store are built without (the menus then stay in the
# window). See PORTING.md.
option(MAVERNIX_WAYLAND_MENUS "Top-bar menus and Hide Others (private Qt API: only runs on the Qt it was built with)" OFF)
find_package(Qt6 6.2 REQUIRED COMPONENTS Widgets Network)
find_package(Qt6 QUIET COMPONENTS DBus Svg)
if(MAVERNIX_WAYLAND_MENUS)
    find_package(Qt6 QUIET COMPONENTS GuiPrivate)
endif()
find_package(PkgConfig QUIET)

# The apps to build: a folder of apps/ each. packaging/make-bundle builds one.
set(MAVERNIX_APPS "textedit;activity-monitor;font-book;stickies;notes;ical;mail;terminal;quicktime;preview" CACHE STRING "Which apps to build, as a ;-separated list of folders of apps/")

include(GNUInstallDirs)
add_subdirectory(style)

# Every app is built the same way: its target links the shared style and installs
# next to the others (a bundle's prefix, see packaging/).
function(mavernix_app target)
    target_compile_definitions(${target} PRIVATE QT_NO_CAST_FROM_ASCII MAVERNIX_APPS_VERSION="${PROJECT_VERSION}")
    target_link_libraries(${target} PRIVATE mavernix-aqua)
    if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        target_compile_options(${target} PRIVATE -Wall -Wextra)
    endif()
    install(TARGETS ${target} RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
endfunction()

foreach(app IN LISTS MAVERNIX_APPS)
    add_subdirectory(apps/${app})
endforeach()

include(CTest)
if(BUILD_TESTING)
    add_executable(test_zip tests/test_zip.cpp)
    target_link_libraries(test_zip PRIVATE mavernix-aqua)
    add_test(NAME zip COMMAND test_zip)
endif()
