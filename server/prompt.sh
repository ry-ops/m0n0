# m0n0 prompt: >host / path [GT] branch +n _
# Status by inversion and dimming only, never colour. Needs bash 5.1+.
# Installed to /usr/lib/m0n0/prompt.sh and linked from /etc/profile.d/m0n0-prompt.sh.
# Opt out: export M0N0_PROMPT=0, or create ~/.config/m0n0/no-prompt.

[ -n "${BASH_VERSION:-}" ] || return 0
[[ $- == *i* ]] || return 0
[[ ${TERM:-dumb} != dumb ]] || return 0
[[ ${M0N0_PROMPT:-1} != 0 && ! -e ${XDG_CONFIG_HOME:-$HOME/.config}/m0n0/no-prompt ]] || return 0
(( BASH_VERSINFO[0] > 5 || (BASH_VERSINFO[0] == 5 && BASH_VERSINFO[1] >= 1) )) || return 0

_m0n0_t0=
# Start the timer from PS0, which bash expands once per command line, right
# before running it, and never for an empty line or for PROMPT_COMMAND hooks.
# (A DEBUG trap also fires for other prompt hooks, such as systemd's on
# Ubuntu 26.04, and then counted idle time.) The arithmetic assigns in this
# shell and the zero-length substring prints nothing.
if [[ $PS0 != *_m0n0_t0* ]]; then
  PS0='${_m0n0_t0:0:$(( _m0n0_t0=${EPOCHREALTIME/[.,]/}, 0 ))}'"${PS0-}"
fi

_m0n0_prompt() {
  local ec=$? d='\[\e[2m\]' b='\[\e[1m\]' i='\[\e[7m\]' r='\[\e[0m\]' p br n dur= s=
  if [[ -n $_m0n0_t0 ]]; then
    local a=$_m0n0_t0 z=${EPOCHREALTIME//[.,]/}
    local us=$(( z - a ))
    (( us >= 2000000 )) && dur=$(printf '%d.%ds' $(( us / 1000000 )) $(( us % 1000000 / 100000 )))
  fi
  _m0n0_t0=
  p=${PWD/#$HOME/\~}; p=${p#/}; p=${p//\// / }
  [[ -z $p ]] && p=/
  (( ec != 0 )) && s+="${i}[!! $(printf '%03d' "$ec")]${r} "
  s+="${b}>${HOSTNAME%%.*} / ${p}${r}"
  if br=$(git symbolic-ref --short HEAD 2>/dev/null); then
    n=$(git status --porcelain 2>/dev/null | wc -l)
    s+=" ${d}[GT] ${br}"
    (( n )) && s+=" +${n}"
    s+="${r}"
  fi
  [[ -n $dur ]] && s+=" ${d}[..] ${dur}${r}"
  PS1="${s} ${b}_${r} "
}

# Run first, so $? is still the user's exit code; keep anything already there.
if [[ " ${PROMPT_COMMAND[*]:-} " == *" _m0n0_prompt "* ]]; then
  :
elif [[ ${PROMPT_COMMAND@a} == *a* ]]; then
  PROMPT_COMMAND=(_m0n0_prompt "${PROMPT_COMMAND[@]}")
elif [[ -n ${PROMPT_COMMAND:-} ]]; then
  PROMPT_COMMAND=(_m0n0_prompt "$PROMPT_COMMAND")
else
  PROMPT_COMMAND=(_m0n0_prompt)
fi
