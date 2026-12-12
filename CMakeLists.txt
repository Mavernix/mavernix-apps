cmake_minimum_required(VERSION 3.16)
project(mavernix-apps VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)

find_package(Qt6 6.2 REQUIRED COMPONENTS Widgets Network)
find_package(Qt6 QUIET COMPONENTS DBus GuiPrivate Svg)
find_package(PkgConfig QUIET)

# The apps to build: a folder of apps/ each. packaging/make-bundle builds one.
set(MAVERNIX_APPS "textedit" CACHE STRING "Which apps to build, as a ;-separated list of folders of apps/")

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
