package dev.tagplus;

/** Extra per-player data stashed on the render state by the mixins. */
public interface TagPlusStateAccess {
    void tagplus$set(boolean local, int health, int maxHealth, int ping, int head, int chest, int legs, int feet);

    boolean tagplus$isLocal();

    int tagplus$health();

    int tagplus$maxHealth();

    /** Latency in ms, or 0 when unknown (singleplayer). */
    int tagplus$ping();

    /** Crack stage 0 (none) to 9 for slot 0=head, 1=chest, 2=legs, 3=feet. */
    int tagplus$stage(int slot);
}
