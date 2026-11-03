
function expand_repo_dir(){

    local repo_name=${1%%/*}
    local repo_subdir
    if [[ ${1} == */* ]] ; then
        repo_subdir=${1#*/}
    fi
    shift

    local repo_dir
    if ! repo_dir=$(repos "${repo_file[@]}" -get-dir ${repo_name} "$@" 2>/dev/null) ; then
        return 1
    fi

    echo "${repo_dir}/${repo_subdir}"
}

function rcd(){
    local repo_file=()
    case $1 in
        -F) repo_file=(-F $2) ; shift ; shift ;;
        --help) man ${FUNCNAME[0]} ; return ;;
        -h)
        echo "rcd : 'repos-cd' is a shell function to cd to repos
by their names in ~/.config/repos.yml.  This function
has AUTOCOMPLETE based on the repos listed in ~/.config/repos.yml

Usage:

    rcd REPO-NAME/SUBDIR

See 'man rcd' or '${FUNCNAME[0]} --help' for more information."
        return ;;
    esac

    local dir
    if ! dir=$(expand_repo_dir $1) ; then
        _repos_error "No repo '$1' in ~/.config/repos.yml"
        return 1
    fi

    if [[ -v __shell_grayscale ]] ; then
        printf "cd $dir\n"
    else
        printf "\033[33mcd $dir\033[0m\n"
    fi
    cd $dir
}

function rd(){
    if [[ -z ${1:-} ]] ; then
        _repos_error "A repo name is required as an argument"
        return 1
    fi
    expand_repo_dir $1
}

function rvi(){
    local path
    if ! path=$(expand_repo_dir $1) ; then
        _repos_error "No repo '$1' in ~/.config/repos.yml"
        return 1
    fi
    vim $path
}

function _repos_error(){
    if [[ -v __shell_grayscale ]] ; then
        printf "${FUNCNAME[1]}: ERROR: $*\n" >&2
    else
        printf "${FUNCNAME[1]}: \033[1;31mERROR\033[0m: $*\n" >&2
    fi
}



function rmv(){
    local -a to_move
    local colon_found=false
    for tm in "$@" ; do
        if [[ ${tm} == ":" ]] ; then
            shift
            colon_found=true
            break
        fi
        shift
        to_move+=("${tm}")
    done
    if [[ "${colon_found}" == false ]] ; then
        _repos_error "rmv requires colon"
        return 1
    fi
    local dest=${1}
    if [[ -z "${dest}" ]] ; then
        _repos_error "Destination not specified"
        return 1
    fi

    local true_dest
    if ! true_dest=$(expand_repo_dir ${dest}) ; then
        _repos_error "No repo '$1' in ~/.config/repos.yml"
        return 1
    fi

    local display_true_dest=$(printf "%s\033[1m%s\033[0m/%s\n" \
        ${true_dest%%${dest}} ${dest%%/*} ${dest#*/})
    echo "mv ${to_move[@]} ${display_true_dest}"
    mv "${to_move[@]}" ${true_dest}
}


orepos(){
    case $1 in
        --help) man ${FUNCNAME[0]} ; return ;;
        -h) printf "${FUNCNAME[0]} NAME [repos-arguments]\n\n\tShortcut for 'repos -F ~/.config/repos/\${NAME}.yml -no-fetch \"\$@\"\n" ; return ;;
    esac
    local name=$1 ; shift
    repos -F $HOME/.config/repos/${name}.yml -no-fetch "$@"
}

orcd(){
    local repo_file_basename=$1
    local dir=$2
    if ! dir="$(expand_repo_dir ${dir} -F ${HOME}/.config/repos/${repo_file_basename}.yml)" ; then
        echo "${FUNCNAME[0]}: ERROR: Could not get directory of repo '${repo_name}' in '${HOME}/.config/${repo_file_basename}.yml'"
        return 1
    fi
    printf "\033[33mcd ${dir}\033[0m\n"
    cd "$dir"
}

if ! [ -e ~/.config/repos.yml ] ; then
    printf "\033[33mrepos_completion.bash : WARNING: No '~/.config/repos.yml' file found.\n" >&2
    printf "The 'rcd' command and some subcommands of 'repos' need this file to exist\n" >&2
    printf "Consider doing \n" >&2
    printf "    'repos find DIR --merge [--recursive]'\n" >&2
    printf "to add all repos inside DIR to ~/.config/repos.yml or\n" >&2
    printf "    'repos add'\n" >&2
    printf "from within a git repository to add PWD as a git repo\033[0m\n" >&2
fi
