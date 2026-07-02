#!/usr/bin/env bash

timeTreshhold=1000;

function millis() {
  date +%s%3N  
}

currentMillis=$(millis)
layouts=($(hyprctl getoption input:kb_layout -j | grep -Po '(?<="str": ")[\w,]+(?=", "set")' | tr ',' ' '))
currentLayout=$(hyprctl devices -j  | grep -m1 -Po '(?<=active_layout_index": )\d')
layoutCount=${#layouts[@]}

if [[ -f /tmp/language.txt ]]; then
    read -r lastLayout lastMillis < /tmp/language.txt
else
    lastLayout=$(( (currentLayout + 1) % layoutCount))
    lastMillis=$currentMillis
fi

if (( (lastMillis + timeTreshhold) < currentMillis )); then
    # echo "second elapsed, using cached"
    if (( currentLayout == lastLayout )); then
        echo "$currentLayout $(millis)" > "/tmp/language.txt"
        currentLayout=$(( (currentLayout + 1) % layoutCount ))
    else
        echo "$currentLayout $(millis)" > "/tmp/language.txt"
        currentLayout=$lastLayout
    fi
else
    #echo "second not elapsed, next"
    currentLayout=$(( (currentLayout + 1) % layoutCount ))
    echo "$currentLayout $(millis)" > "/tmp/language.txt"
fi

hyprctl switchxkblayout all "$currentLayout"
