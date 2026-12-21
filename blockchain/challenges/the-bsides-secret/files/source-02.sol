contract Setup {
    BSidesSecret public immutable TARGET;
    address public immutable PLAYER;

    constructor(bytes32 encryptedFlag_, bytes32 hashedFlag_, address playerAddress) {
        require(playerAddress != address(0), "Invalid player");
        TARGET = new BSidesSecret(encryptedFlag_, hashedFlag_);
        PLAYER = playerAddress;
    }

    function isSolved() external view returns (bool) {
        return TARGET.solver() == PLAYER;
    }
}
