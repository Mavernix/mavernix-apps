find_package(Qt6 REQUIRED COMPONENTS PrintSupport)

add_executable(mavernix-textedit
    src/main.cpp
    src/TextEdit.cpp
    src/Panels.cpp
    src/Ruler.cpp
    src/Formats.cpp)
target_link_libraries(mavernix-textedit PRIVATE Qt6::PrintSupport)
mavernix_app(mavernix-textedit)
install(FILES data/mavernix-textedit.desktop DESTINATION ${CMAKE_INSTALL_DATADIR}/applications)
install(FILES data/mavernix-textedit.svg DESTINATION ${CMAKE_INSTALL_DATADIR}/icons/hicolor/scalable/apps)
