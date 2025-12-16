// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract EnergyTrading {
    
    struct EnergyTrade {
        uint256 id;
        address supplier;
        address buyer;
        string energyType;
        uint256 energyAmount; // in units (scaled by 100 for decimals)
        uint256 pricePerUnit; // in wei per unit
        uint256 totalPrice;
        TradeStatus status;
        uint256 createdAt;
        uint256 completedAt;
    }
    
    enum TradeStatus {
        Pending,
        Confirmed,
        Completed,
        Cancelled
    }
    
    // State variables
    mapping(uint256 => EnergyTrade) public trades;
    mapping(address => uint256) public energyBalances;
    mapping(address => uint256[]) public userTrades;
    
    uint256 public nextTradeId;
    address public owner;
    
    // Events
    event TradeCreated(
        uint256 indexed tradeId,
        address indexed supplier,
        string energyType,
        uint256 energyAmount,
        uint256 pricePerUnit
    );
    
    event TradeCompleted(
        uint256 indexed tradeId,
        address indexed supplier,
        address indexed buyer,
        uint256 energyAmount,
        uint256 totalPrice
    );
    
    event EnergyTransferred(
        address indexed from,
        address indexed to,
        uint256 amount
    );
    
    // Modifiers
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner can call this function");
        _;
    }
    
    modifier tradeExists(uint256 _tradeId) {
        require(_tradeId < nextTradeId, "Trade does not exist");
        _;
    }
    
    modifier onlySupplier(uint256 _tradeId) {
        require(trades[_tradeId].supplier == msg.sender, "Only supplier can call this");
        _;
    }
    
    modifier onlyBuyer(uint256 _tradeId) {
        require(trades[_tradeId].buyer == msg.sender, "Only buyer can call this");
        _;
    }
    
    // Constructor
    constructor() {
        owner = msg.sender;
        nextTradeId = 1;
    }
    
    // Create a new energy trade (for selling)
    function createTrade(
        string memory _energyType,
        uint256 _energyAmount,
        uint256 _pricePerUnit
    ) public returns (uint256) {
        require(_energyAmount > 0, "Energy amount must be greater than 0");
        require(_pricePerUnit > 0, "Price per unit must be greater than 0");
        
        uint256 totalPrice = _energyAmount * _pricePerUnit;
        
        EnergyTrade memory newTrade = EnergyTrade({
            id: nextTradeId,
            supplier: msg.sender,
            buyer: address(0),
            energyType: _energyType,
            energyAmount: _energyAmount,
            pricePerUnit: _pricePerUnit,
            totalPrice: totalPrice,
            status: TradeStatus.Pending,
            createdAt: block.timestamp,
            completedAt: 0
        });
        
        trades[nextTradeId] = newTrade;
        userTrades[msg.sender].push(nextTradeId);
        
        emit TradeCreated(nextTradeId, msg.sender, _energyType, _energyAmount, _pricePerUnit);
        
        nextTradeId++;
        return nextTradeId - 1;
    }
    
    // Buy energy from an existing trade
    function buyEnergy(uint256 _tradeId) 
        public 
        payable 
        tradeExists(_tradeId) 
    {
        EnergyTrade storage trade = trades[_tradeId];
        
        require(trade.status == TradeStatus.Pending, "Trade is not available");
        require(trade.supplier != msg.sender, "Cannot buy your own energy");
        require(msg.value >= trade.totalPrice, "Insufficient payment");
        
        // Update trade
        trade.buyer = msg.sender;
        trade.status = TradeStatus.Completed;
        trade.completedAt = block.timestamp;
        
        // Update energy balances
        energyBalances[msg.sender] += trade.energyAmount;
        
        // Add trade to buyer's history
        userTrades[msg.sender].push(_tradeId);
        
        // Transfer payment to supplier
        payable(trade.supplier).transfer(trade.totalPrice);
        
        // Refund excess payment
        if (msg.value > trade.totalPrice) {
            payable(msg.sender).transfer(msg.value - trade.totalPrice);
        }
        
        emit TradeCompleted(_tradeId, trade.supplier, msg.sender, trade.energyAmount, trade.totalPrice);
        emit EnergyTransferred(trade.supplier, msg.sender, trade.energyAmount);
    }
    
    // Sell energy from user's balance
    function sellMyEnergy(
        string memory _energyType,
        uint256 _energyAmount,
        uint256 _pricePerUnit
    ) public returns (uint256) {
        require(energyBalances[msg.sender] >= _energyAmount, "Insufficient energy balance");
        require(_energyAmount > 0, "Energy amount must be greater than 0");
        require(_pricePerUnit > 0, "Price per unit must be greater than 0");
        
        // Reduce seller's energy balance
        energyBalances[msg.sender] -= _energyAmount;
        
        // Create trade
        uint256 tradeId = createTrade(_energyType, _energyAmount, _pricePerUnit);
        
        return tradeId;
    }
    
    // Get trade details
    function getTrade(uint256 _tradeId) 
        public 
        view 
        tradeExists(_tradeId) 
        returns (EnergyTrade memory) 
    {
        return trades[_tradeId];
    }
    
    // Get user's energy balance
    function getEnergyBalance(address _user) public view returns (uint256) {
        return energyBalances[_user];
    }
    
    // Get user's trade history
    function getUserTrades(address _user) public view returns (uint256[] memory) {
        return userTrades[_user];
    }
    
    // Get all pending trades
    function getPendingTrades() public view returns (uint256[] memory) {
        uint256[] memory pendingTradeIds = new uint256[](nextTradeId - 1);
        uint256 count = 0;
        
        for (uint256 i = 1; i < nextTradeId; i++) {
            if (trades[i].status == TradeStatus.Pending) {
                pendingTradeIds[count] = i;
                count++;
            }
        }
        
        // Resize array to actual count
        uint256[] memory result = new uint256[](count);
        for (uint256 i = 0; i < count; i++) {
            result[i] = pendingTradeIds[i];
        }
        
        return result;
    }
    
    // Emergency functions (owner only)
    function cancelTrade(uint256 _tradeId) 
        public 
        onlyOwner 
        tradeExists(_tradeId) 
    {
        require(trades[_tradeId].status == TradeStatus.Pending, "Can only cancel pending trades");
        trades[_tradeId].status = TradeStatus.Cancelled;
    }
    
    // Add energy to user's balance (for testing/admin purposes)
    function addEnergyBalance(address _user, uint256 _amount) public onlyOwner {
        energyBalances[_user] += _amount;
        emit EnergyTransferred(address(0), _user, _amount);
    }
    
    // Get contract balance
    function getContractBalance() public view returns (uint256) {
        return address(this).balance;
    }
    
    // Withdraw contract balance (owner only)
    function withdraw() public onlyOwner {
        payable(owner).transfer(address(this).balance);
    }
}




