# Sourced only for standalone gameplay. Asset tools and the editor use their
# own launch paths. Keep full Python support available for tool-driven runs.
jinci_standalone_args=(-game)
if [[ ${JINCI_PLAY_TOOLS:-0} != 1 ]]; then
    jinci_standalone_args+=(-DisablePython)
fi
