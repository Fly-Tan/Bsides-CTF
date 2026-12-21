import {Guess} from "./DullRide.sol";

contract Setup {
    Guess public guessContract;

    constructor() {
        guessContract = new Guess();
    }

    function isSolved() external view returns (bool) {
        return guessContract.solved();
    }
}
