contract BSidesSecret {
    bytes32 private encryptedFlag;
    bytes32 private hashedFlag;
    address public solver;

    event Voice(uint256 indexed severity);

    constructor(bytes32 encryptedFlag_, bytes32 hashedFlag_) {
        encryptedFlag = encryptedFlag_;
        hashedFlag = hashedFlag_;
    }

    function talk(bytes32 key) external {
        bytes32 flag = key ^ encryptedFlag;
        if (keccak256(abi.encode(flag)) == hashedFlag) {
            solver = msg.sender;
            emit Voice(5);
        } else {
            emit Voice(block.timestamp % 5);
        }
    }

    function whisperLegacyABI(
        string memory voter,
        string memory support,
        string memory weight
    ) external returns (bool) {
        emit WhisperLegacyABI(voter, support, weight);
        return true;
    }
}
