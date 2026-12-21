mistakes += wrong;
if (new_level % 4 == 0) {
    if (mistakes == 0)
        event = (new_level == 16) ? 4 : 2;   // accepted
    else {
        event = 3;                            // rejected
        level = block_start;                  // repeat this four-level block
    }
    mistakes = 0;
}
