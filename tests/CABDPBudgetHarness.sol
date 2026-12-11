// SPDX-License-Identifier: MIT
pragma solidity 0.8.19;
import "../contracts/CABDPGroup.sol";
/// Test fixture only. Never used by the smoke runner or production ABI.
contract CABDPBudgetHarness is CABDPGroup {
    function seedPriorSpend(uint256 id, uint256 e, uint256 d) external onlyController {
        require(policies[id].patient != address(0) && e <= allowance[id] && d <= DELTA_CAP);
        epsilonSpent[id] = e; deltaSpent[id] = d;
    }
}
