// SPDX-License-Identifier: MIT
pragma solidity 0.8.19;

/// Aggregate-only experimental deployment. No raw record references or keys.
/// Noise, authenticated encryption and actual delivery remain trusted off-chain.
contract CABDPGroup {
    uint256 public constant SCALE = 1e6;
    uint256 public constant GAUSSIAN_DELTA = 1e13;
    uint256 public constant DELTA_CAP = 3e13;
    address public immutable controller;
    uint256 public epoch = 1;
    uint256 public maxPending = 8;
    uint256 public maxPendingPerRequester = 2;
    uint256 public pending;
    bool public paused;
    uint256 public acceptedCount;
    uint256 public committedCount;
    uint256 public abortedCount;
    uint256 public expiredCount;
    uint256 public deliveryAttestedCount;
    enum Status { Absent, Reserved, Committed, Aborted, Expired }
    struct Policy {
        address patient;
        uint256 version;
        uint256 until;
        uint8 purpose;
        uint8 access;
        uint8 sensitivity;
        bool consent;
        bool revoked;
    }
    struct Query {
        bytes32 definition;
        bytes32 dataset;
        uint256 rangeScaled;
        uint8 purpose;
        uint8 minAccess;
    }
    struct Request {
        address requester;
        uint256 patient;
        uint256 version;
        uint256 epoch;
        bytes32 query;
        uint8 access;
    }
    struct Proposal {
        bytes32 query;
        address requester;
        uint256[] members;
        uint256[] requests;
        uint8 mechanism;
        uint256 epsilon;
        uint256 delta;
        uint256 deadline;
    }
    struct Reservation {
        Status status;
        uint256 epoch;
        address requester;
        bytes32 query;
        uint8 mechanism;
        uint256 epsilon;
        uint256 delta;
        uint256 sensitivity;
        uint256 deadline;
        bytes32 context;
        bytes32 ciphertextHash;
        string cid;
        bool capacityReleased;
        bool deliveryAttested;
        bool computationStarted;
        bytes32 publicationCommitment;
        uint256[] members;
        uint256[] requests;
    }
    mapping(uint256 => Policy) public policies;
    mapping(address => uint8) public roles; // 1 clinician,2 researcher,3 analyst,4 commercial
    mapping(bytes32 => Query) public queries;
    mapping(uint256 => Request) public requests;
    mapping(uint256 => uint256) public allowance;
    mapping(uint256 => uint256) public epsilonSpent;
    mapping(uint256 => uint256) public deltaSpent;
    mapping(uint256 => mapping(uint256 => bytes32)) public memberUsed;
    mapping(address => uint256) public pendingByRequester;
    mapping(bytes32 => bool) public tickets;
    mapping(bytes32 => Reservation) private reservations;
    event Transition(bytes32 indexed id, Status previous, Status current, address actor, bytes32 reason);
    event Charged(bytes32 indexed id, uint256 indexed patient, uint256 epsilon, uint256 delta);
    event PolicyChanged(uint256 indexed patient, uint256 version);
    event EpochAdvanced(uint256 epoch);
    event DeliveryAttested(bytes32 indexed id, address indexed recipient);
    event ControlsChanged(bool paused, uint256 globalLimit, uint256 requesterLimit);
    event TicketApproved(bytes32 indexed id, address indexed requester);
    event ComputationStarted(bytes32 indexed id);
    modifier onlyController() { require(msg.sender == controller, "CONTROLLER"); _; }
    constructor() { controller = msg.sender; }

    function registerPatient(uint256 id, address patient) external onlyController {
        require(id != 0 && patient != address(0) && policies[id].patient == address(0), "PATIENT");
        policies[id].patient = patient;
        allowance[id] = 5e6;
    }
    function setPolicy(uint256 id, uint8 purpose, uint8 access, uint8 sensitivity,
        uint256 until, bool consent, bool revoked) external {
        Policy storage p = policies[id];
        require(p.patient != address(0) && (msg.sender == controller || msg.sender == p.patient), "POLICY_ACTOR");
        require(purpose <= 4 && access <= 3 && sensitivity <= 2, "POLICY_ENUM");
        p.version++; p.purpose = purpose; p.access = access; p.sensitivity = sensitivity;
        p.until = until; p.consent = consent; p.revoked = revoked;
        emit PolicyChanged(id, p.version);
    }
    function setRole(address who, uint8 role) external onlyController {
        require(who != address(0) && role <= 4, "ROLE"); roles[who] = role;
    }
    function permitted(address who, uint8 purpose) public view returns (bool) {
        uint8 role = roles[who];
        return (role == 1 && (purpose == 2 || purpose == 3)) ||
            (role == 2 && (purpose == 0 || purpose == 1 || purpose == 3)) ||
            (role == 3 && purpose == 1) || (role == 4 && purpose == 4);
    }
    function registerQuery(bytes32 id, bytes32 definition, bytes32 dataset,
        uint256 rangeScaled, uint8 purpose, uint8 minAccess) external onlyController {
        require(id != 0 && queries[id].definition == 0 && definition != 0 && dataset != 0, "QUERY");
        require(rangeScaled > 0 && rangeScaled <= 1e12 && purpose <= 4 && minAccess > 0 && minAccess <= 3, "QUERY_SCOPE");
        queries[id] = Query(definition, dataset, rangeScaled, purpose, minAccess);
    }
    function authorizeRequest(uint256 requestId, uint256 patient, bytes32 query, uint8 access) external {
        require(requestId != 0 && requests[requestId].requester == address(0), "REQUEST_ID");
        Request memory r = Request(msg.sender, patient, policies[patient].version, epoch, query, access);
        _validate(r);
        requests[requestId] = r;
    }
    function _validate(Request memory r) internal view {
        Policy storage p = policies[r.patient]; Query storage q = queries[r.query];
        require(p.patient != address(0) && q.definition != 0, "MEMBER_QUERY");
        require(r.epoch == epoch && p.version == r.version && p.version > 0, "VERSION_EPOCH");
        require(p.consent && !p.revoked && beforeDeadline(block.timestamp, p.until), "CONSENT");
        require(permitted(r.requester, q.purpose) && p.purpose == q.purpose, "PURPOSE_ROLE");
        require(r.access >= q.minAccess && r.access <= p.access && r.access <= 3, "ACCESS");
    }
    function reduceAllowance(uint256 id, uint256 value) external {
        require(msg.sender == controller || msg.sender == policies[id].patient, "BUDGET_ACTOR");
        require(value <= allowance[id] && value >= epsilonSpent[id], "NO_TOPUP"); allowance[id] = value;
    }
    function controls(bool stop, uint256 globalLimit, uint256 requesterLimit) external onlyController {
        require(globalLimit > 0 && requesterLimit > 0 && requesterLimit <= globalLimit, "LIMITS");
        paused = stop; maxPending = globalLimit; maxPendingPerRequester = requesterLimit;
        emit ControlsChanged(stop, globalLimit, requesterLimit);
    }
    function advanceEpoch() external onlyController {
        require(epoch < 3 && pending == 0, "EPOCH_PENDING"); epoch++; emit EpochAdvanced(epoch);
    }
    function sqrt(uint256 x) internal pure returns (uint256 y) {
        if (x == 0) return 0; uint256 z = (x + 1) / 2; y = x;
        while (z < y) { y = z; z = (x / z + z) / 2; }
    }
    function beforeDeadline(uint256 timestamp, uint256 deadline) public pure returns (bool) {
        return timestamp < deadline;
    }
    function timeScore(uint256 timestamp, uint256 until) public pure returns (uint256) {
        if (!beforeDeadline(timestamp, until)) return 0;
        uint256 remaining = until - timestamp;
        return remaining < 180 days ? 100000 : remaining < 365 days ? 500000 : 1000000;
    }
    function budgetAvailable(uint256 id, uint256 e, uint256 d) public view returns (bool) {
        return policies[id].patient != address(0) && e <= allowance[id] - epsilonSpent[id]
            && d <= DELTA_CAP - deltaSpent[id];
    }
    function epsilon(uint256 id) public view returns (uint256) {
        Policy storage p = policies[id]; require(p.patient != address(0) && p.access > 0 && block.timestamp < p.until, "EPS_POLICY");
        uint256 ps = p.purpose == 0 ? 200000 : p.purpose == 1 ? 500000 : p.purpose == 2 ? 800000 : p.purpose == 3 ? 650000 : 1000000;
        uint256 a = p.access == 1 ? 200000 : p.access == 2 ? 500000 : 1000000;
        uint256 t = timeScore(block.timestamp, p.until);
        uint256 s = p.sensitivity == 2 ? 100000 : p.sensitivity == 1 ? 500000 : 1000000;
        uint256 g = sqrt(sqrt(ps * a * t * s)); if (g < 141421) g = 141421;
        return 100000 + 900000 * ((g - 141421) * 1000000 / (1000000 - 141421)) / 1000000;
    }
    function proposalId(Proposal calldata p) public view returns (bytes32) {
        return keccak256(abi.encode(block.chainid, address(this), epoch, p));
    }
    function approveTicket(Proposal calldata p) external onlyController returns (bytes32 id) {
        id = proposalId(p); require(!tickets[id] && reservations[id].status == Status.Absent, "TICKET_USED");
        tickets[id] = true;
        emit TicketApproved(id, p.requester);
    }
    function reserve(Proposal calldata p) external onlyController returns (bytes32 id) {
        require(!paused && p.members.length >= 25 && p.members.length == p.requests.length, "GROUP");
        require(p.mechanism <= 2 && p.delta == (p.mechanism == 1 ? GAUSSIAN_DELTA : 0), "DELTA");
        require(pending < maxPending && pendingByRequester[p.requester] < maxPendingPerRequester, "PENDING_CAP");
        require(beforeDeadline(block.timestamp, p.deadline), "DEADLINE");
        id = proposalId(p); require(tickets[id] && reservations[id].status == Status.Absent, "TICKET");
        uint256 minimum = type(uint256).max;
        for (uint256 i; i < p.members.length; i++) {
            uint256 pid = p.members[i]; require(i == 0 || pid > p.members[i-1], "ORDER");
            Request memory r = requests[p.requests[i]];
            require(r.patient == pid && r.requester == p.requester && r.query == p.query, "REQUEST_BINDING");
            _validate(r); require(p.deadline <= policies[pid].until, "DEADLINE_POLICY");
            require(memberUsed[epoch][pid] == 0, "MEMBER_USED");
            uint256 e = epsilon(pid); if (e < minimum) minimum = e;
            require(budgetAvailable(pid, p.epsilon, p.delta), "BUDGET");
        }
        require(p.epsilon == minimum, "MIN_EPSILON");
        Reservation storage z = reservations[id]; z.status = Status.Reserved; z.epoch = epoch;
        z.requester = p.requester; z.query = p.query; z.mechanism = p.mechanism;
        z.epsilon = p.epsilon; z.delta = p.delta; z.deadline = p.deadline;
        uint256 range = queries[p.query].rangeScaled;
        z.sensitivity = (range + p.members.length - 1) / p.members.length;
        z.members = p.members; z.requests = p.requests;
        uint256[] memory versions = new uint256[](p.members.length);
        for (uint256 i; i < p.members.length; i++) {
            uint256 pid = p.members[i]; versions[i] = policies[pid].version;
            epsilonSpent[pid] += p.epsilon; deltaSpent[pid] += p.delta; memberUsed[epoch][pid] = id;
            emit Charged(id, pid, p.epsilon, p.delta);
        }
        z.context = keccak256(abi.encode(block.chainid,address(this),id,epoch,p.requester,
            queries[p.query],p.mechanism,p.epsilon,p.delta,z.sensitivity,keccak256(abi.encode(p.members)),keccak256(abi.encode(versions))));
        tickets[id] = false; pending++; pendingByRequester[p.requester]++; acceptedCount++;
        emit Transition(id, Status.Absent, Status.Reserved, msg.sender, bytes32(0));
    }
    function effectiveStatus(bytes32 id) public view returns (Status) {
        Reservation storage z = reservations[id];
        if ((z.status == Status.Reserved || z.status == Status.Committed) &&
            (!beforeDeadline(block.timestamp, z.deadline) || z.epoch != epoch)) return Status.Expired;
        return z.status;
    }
    function _live(Reservation storage z) internal view {
        uint256 minimum = type(uint256).max;
        for (uint256 i; i < z.members.length; i++) {
            _validate(requests[z.requests[i]]);
            uint256 e = epsilon(z.members[i]); if (e < minimum) minimum = e;
        }
        require(minimum == z.epsilon, "EPS_CHANGED");
    }
    function commitmentFor(bytes32 id, bytes32 ciphertextHash, string calldata cid) public view returns (bytes32) {
        return keccak256(abi.encode(reservations[id].context, ciphertextHash, keccak256(bytes(cid))));
    }
    /// Irreversible one-time engine opportunity; local loss after this burns the sample opportunity.
    function beginComputation(bytes32 id) external onlyController {
        Reservation storage z = reservations[id];
        require(effectiveStatus(id) == Status.Reserved && !z.computationStarted, "COMPUTATION_STATE");
        _live(z); z.computationStarted = true; emit ComputationStarted(id);
    }
    function computationState(bytes32 id) external view returns (bool) {
        return reservations[id].computationStarted;
    }
    function finalize(bytes32 id, bytes32 ciphertextHash, string calldata cid, bytes32 claimedCommitment) external onlyController {
        Reservation storage z = reservations[id]; require(effectiveStatus(id) == Status.Reserved, "NOT_RESERVED");
        require(ciphertextHash != 0 && bytes(cid).length > 0 && bytes(cid).length <= 128, "CIPHERTEXT");
        require(claimedCommitment == commitmentFor(id, ciphertextHash, cid), "PUBLICATION_BINDING");
        z.publicationCommitment = claimedCommitment;
        _live(z); require(z.computationStarted, "NO_COMPUTATION");
        z.ciphertextHash = ciphertextHash; z.cid = cid; z.status = Status.Committed; committedCount++;
        emit Transition(id, Status.Reserved, Status.Committed, msg.sender, bytes32(0));
    }
    function canDisclose(bytes32 id, address recipient) external view returns (bool) {
        Reservation storage z = reservations[id]; require(effectiveStatus(id) == Status.Committed && recipient == z.requester, "RECIPIENT_STATE");
        _live(z); return true;
    }
    function _free(Reservation storage z) internal {
        if (!z.capacityReleased) { z.capacityReleased = true; pending--; pendingByRequester[z.requester]--; }
    }
    /// Service attestation of completed transport, NOT proof of recipient viewing.
    function acknowledgeDelivery(bytes32 id) external onlyController {
        Reservation storage z = reservations[id]; require(effectiveStatus(id) == Status.Committed, "NOT_COMMITTED");
        require(!z.deliveryAttested, "DELIVERY_ALREADY_ATTESTED");
        _live(z); z.deliveryAttested = true; deliveryAttestedCount++; _free(z);
        emit DeliveryAttested(id, z.requester);
    }
    function abort(bytes32 id, bytes32 reason) external {
        Reservation storage z = reservations[id]; require(msg.sender == controller || msg.sender == z.requester, "ABORT_ACTOR");
        require(z.status == Status.Reserved || z.status == Status.Committed, "TERMINAL");
        require(!z.deliveryAttested, "ALREADY_DELIVERED");
        Status prev = z.status; bool expired = effectiveStatus(id) == Status.Expired;
        z.status = expired ? Status.Expired : Status.Aborted; _free(z);
        if (expired) expiredCount++; else abortedCount++;
        emit Transition(id, prev, z.status, msg.sender, reason);
    }
    function record(bytes32 id) external view returns (Status,uint256,uint256,bytes32,bytes32,string memory) {
        Reservation storage z = reservations[id]; return(effectiveStatus(id),z.epsilon,z.delta,z.context,z.ciphertextHash,z.cid);
    }
    function publication(bytes32 id) external view returns (bytes32, bool) {
        return (reservations[id].publicationCommitment, reservations[id].deliveryAttested);
    }
    function details(bytes32 id) external view returns (uint256,address,bytes32,uint8,uint256,uint256,uint256[] memory,uint256[] memory) {
        Reservation storage z = reservations[id];
        return (z.epoch,z.requester,z.query,z.mechanism,z.sensitivity,z.deadline,z.members,z.requests);
    }
}
