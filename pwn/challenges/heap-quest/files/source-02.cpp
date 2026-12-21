void appraise(Chest c) {
    unsigned long gold = 0;
    for (size_t i = 0; i < c.size; i++)
        gold += (unsigned char)c.items[i];
    printf("The appraiser says this chest is worth %lu gold.\n", gold);
}

void appraise_chest() {
    long idx = get_chest();
    if (idx < 0) return;
    appraise(chests[idx]);   // <-- copie par valeur
}
