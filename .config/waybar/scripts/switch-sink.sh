#!/usr/bin/env bash

# Scan the output of wpctl and switch the audio source to first sink that is
# inactive. This works great if there are two sinks since one of them will be
# inactive.

RAW_AUDIO_SINKS=$(
    wpctl status \
        | awk '/Audio/,/Video/' \
        | awk '/Sinks/,/Sources/'
)

AUDIO_SINKS=($(
    echo "$RAW_AUDIO_SINKS" \
    | grep -Po  '(?<=   )\d+(?=\. )'
))

CURRENT_SINK=$(
    echo "$RAW_AUDIO_SINKS" \
    | grep -Po  '(?<=\*   )\d+(?=\. )'
)


for SINK_INDEX in "${!AUDIO_SINKS[@]}"; do
    echo "$SINK_INDEX"
    if [[ ${AUDIO_SINKS[SINK_INDEX]} == "$CURRENT_SINK" ]]; then
        break;
    fi
done

TOTAL_SINKS=${#AUDIO_SINKS[@]}
NEXT_SINK=$(( (SINK_INDEX+1) % TOTAL_SINKS ))

wpctl set-default "${AUDIO_SINKS[$NEXT_SINK]}"
