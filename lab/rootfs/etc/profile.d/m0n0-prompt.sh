# M0N0 prompt: >host / path [GT] branch +n _
# Status by inversion and dimming only. Bash 5+.
[[ $- == *i* ]] || return 0
_u_t0=
trap '[[ -z $_u_t0 ]] && _u_t0=$EPOCHREALTIME' DEBUG
_u_prompt() {
  local ec=$? d='\[\e[2m\]' b='\[\e[1m\]' i='\[\e[7m\]' r='\[\e[0m\]' p br n dur=
  if [[ -n $_u_t0 ]]; then
    dur=$(awk -v a="$_u_t0" -v z="$EPOCHREALTIME" 'BEGIN{t=z-a; if(t>=2) printf "%.1fs", t}')
  fi
  _u_t0=
  p=${PWD/#$HOME/\~}; p=${p#/}; p=${p//\// / }
  [[ -z $p ]] && p=/
  local s=""
  (( ec != 0 )) && s+="${i}[!! $(printf '%03d' "$ec")]${r} "
  s+="${b}>$(hostname -s) / ${p}${r}"
  if br=$(git symbolic-ref --short HEAD 2>/dev/null); then
    n=$(git status --porcelain 2>/dev/null | wc -l)
    s+=" ${d}[GT] ${br}$( (( n )) && printf ' +%d' "$n")${r}"
  fi
  [[ -n $dur ]] && s+=" ${d}[..] ${dur}${r}"
  PS1="${s} ${b}_${r} "
}
PROMPT_COMMAND=_u_prompt
