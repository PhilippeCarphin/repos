cmake_minimum_required(VERSION 3.11)

list(APPEND CMAKE_MODULE_PATH ${CMAKE_SOURCE_DIR}/cmake/modules)
list(APPEND CMAKE_MODULE_PATH ${CMAKE_SOURCE_DIR}/cmake/cmake-golang)
project(repos)

if("${CMAKE_INSTALL_PREFIX}" STREQUAL "/usr/local")
    set(CMAKE_INSTALL_PREFIX ${CMAKE_BINARY_DIR}/install-site CACHE FILEPATH "CMake Installation prefix for ${PROJECT_NAME}" FORCE)
    message(STATUS "Setting CMAKE_INSTALL_PREFIX to ${CMAKE_INSTALL_PREFIX}")
endif()

set(MODULE_DESTINATION share/modulefiles CACHE PATH "Destination for environment modules.  Relative paths will taken as relative to \${CMAKE_INSTALL_PREFIX}")

include(orgmanpages)
orgmanpages_add_man_target()

include(CTest)
add_custom_target(check COMMAND CTEST_OUTPUT_ON_FAILURE=true ${CMAKE_CTEST_COMMAND})

set(repos_exec ${CMAKE_BINARY_DIR}/repos)
add_custom_command(
    OUTPUT repos
    COMMAND cd ${CMAKE_SOURCE_DIR}/src && go build -o ${CMAKE_BINARY_DIR}/repos main.go
    DEPENDS src/main.go
)

add_custom_target(build-repos ALL DEPENDS repos)


find_program(SH_TO_MODULEFILE sh_to_modulefile HINTS $ENV{LMOD_DIR} REQUIRED)
add_custom_command(
    OUTPUT ${CMAKE_BINARY_DIR}/modulefile.in
    COMMAND cp ${CMAKE_SOURCE_DIR}/modulefile.in ${CMAKE_BINARY_DIR}/modulefile.in
    COMMAND ${SH_TO_MODULEFILE} ${CMAKE_SOURCE_DIR}/etc/profile.d/rcd.sh >> ${CMAKE_BINARY_DIR}/modulefile.in
    DEPENDS etc/profile.d/rcd.sh ${CMAKE_SOURCE_DIR}/modulefile.in
)
add_custom_target(module-file-preinstall ALL DEPENDS modulefile.in)
install(CODE
    "message(STATUS \"Configuring modulefile\: ${CMAKE_BINARY_DIR}/modulefile\")
    configure_file(${CMAKE_BINARY_DIR}/modulefile.in ${CMAKE_BINARY_DIR}/modulefile @ONLY)
    "
)
install(FILES ${CMAKE_BINARY_DIR}/modulefile DESTINATION ${MODULE_DESTINATION} RENAME repos)

install(PROGRAMS ${repos_exec} DESTINATION bin)
install(DIRECTORY bin/ DESTINATION bin USE_SOURCE_PERMISSIONS PATTERN *~ EXCLUDE PATTERN .* EXCLUDE)
install(
    DIRECTORY libexec/
    DESTINATION libexec
    USE_SOURCE_PERMISSIONS
    PATTERN __pycache__ EXCLUDE
    PATTERN *~ EXCLUDE
    PATTERN .* EXCLUDE
)

install(DIRECTORY share/repos/html/viewer/ DESTINATION share/repos/html/viewer)

install(
    FILES
        share/bash-completion/completions/repos.bash
        share/bash-completion/completions/orepos.bash
        share/bash-completion/completions/rcd.bash
        share/bash-completion/completions/rd.bash
        share/bash-completion/completions/rmv.bash
        share/bash-completion/completions/orcd.bash
    DESTINATION
        share/bash-completion/completions
)

install(
    FILES
        etc/profile.d/rcd.sh
    DESTINATION
        etc/profile.d
)
install(
    FILES
        completions/repos_completion.fish
    DESTINATION
        etc/fish_completion.d
)
install(
    FILES
        completions/repos_completion.zsh
    DESTINATION
        etc/zsh_completion.d
)
