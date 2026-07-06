#!/usr/bin/env bash

# Switch a keyboard in a time sensitive way.
# Recent keyboards are switched to first.

timeTreshhold=1000;

# Return the current time in milliseconds.
millis() {
  date +%s%3N
}

cacheFile="/tmp/$(basename "$0").txt"
layoutsOriginal=($(hyprctl getoption input:kb_layout -j | grep -Po '(?<="str": ")[\w,]+(?=", "set")' | tr ',' ' '))

cacheLoad() {
    if [[ -e $cacheFile ]]; then
        read -r lastLayoutIndex difference lastSwitchTime joinedLayouts < "$cacheFile"
        layouts=($(echo "$joinedLayouts" | tr ',' ' '))
    else 
        lastLayoutIndex=1
        difference=$timeTreshhold
        lastSwitchTime=$(( $(millis) - timeTreshhold ))
        layouts=("${layoutsOriginal[@]}")
    fi

}

findLayoutIndex() {
    index=-1
    for i in "${!layoutsOriginal[@]}"; do
        if [[ "${layoutsOriginal[$i]}" == "$1" ]]; then
            index=$i
            break  # Stop after finding the first match
        fi
    done
    echo "$index"
}

switchLayout() {
    if (( ${#layouts[@]} <= 1 )); then
        return
    fi
    switchTime=$(millis)
    difference=$((switchTime - lastSwitchTime))
    lastSwitchTime=$switchTime
    local layout
    if ((difference >=timeTreshhold)); then
        # Get the elment at lastLayoutIndex
        layout=${layouts[$lastLayoutIndex]}
        # Remove element at lastLayoutIndex
        # Combine elements before index and elements after index
        layouts=( "${layouts[@]:0:$lastLayoutIndex}" "${layouts[@]:$((lastLayoutIndex+1))}" )
        lastLayoutIndex=1
    else
        lastLayoutIndex=$((++lastLayoutIndex % ${#layouts[@]}))
        layout="${layouts[-1]}"  # Access the last element
        unset 'layouts[-1]'    # Remove the last element (quotes required)   
    fi
    layouts=("$layout" "${layouts[@]}")
    keyboardIndex=$(findLayoutIndex "$layout")
    hyprctl switchxkblayout all "$keyboardIndex"
}

cacheSave() {
    joinedLayouts=$(IFS=','; echo "${layouts[*]}")
    echo "$lastLayoutIndex $difference $lastSwitchTime $joinedLayouts" > "$cacheFile"
}

cacheLoad
switchLayout
cacheSave
