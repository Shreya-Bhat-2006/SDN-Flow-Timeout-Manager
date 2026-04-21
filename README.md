# SDN Flow Rule Timeout Manager

## Problem Statement

This project implements a Software Defined Networking (SDN) solution using the POX controller and Mininet to demonstrate flow rule timeout management. The controller dynamically installs, expires, and blocks flow rules based on time.

## Objective

- Implement flow rule lifecycle management
- Demonstrate idle timeout and hard timeout
- Show controller–switch interaction
- Observe and analyze network behavior

## Tools and Technologies

- Mininet (Network Simulation)
- POX Controller (SDN Controller)
- Python 3
- OpenFlow Protocol

## System Overview

- Controller: POX (runs the logic)
- Switch: Open vSwitch (created by Mininet)
- Hosts: h1, h2, h3 (virtual devices)

The controller decides how packets should be handled, and the switch executes those decisions.

## Setup and Execution

### Start POX Controller

```
cd ~/pox
python3 pox.py timeout_controller
```

### Start Mininet

```
sudo mn -c
sudo mn --topo single,3 --controller remote --mac
```

## Working Principle

The system works in three phases based on time:

### Phase 1 (0–15 seconds)

- Flow rule is installed in the switch
- Packets are forwarded normally
- Communication between hosts is successful

### Phase 2 (15–30 seconds)

- Previous rule expires
- Controller installs a new rule dynamically
- Communication continues

### Phase 3 (after 30 seconds)

- No new flow rule is installed
- Packets are dropped
- Communication fails

## Testing

### Ping Test

```
h1 ping h2
```

### Iperf Test

```
h2 iperf -s
h1 iperf -c 10.0.0.2
```

## Expected Output

- Phase 1: Ping and iperf work successfully
- Phase 2: Communication works again after rule expiry
- Phase 3: Ping/iperf fails due to blocked traffic

## Proof of Execution

Screenshots included in the repository:

- Allow phase (traffic working)
- Reinstall phase (rule recreated)
- Block phase (traffic failure)
- Controller logs showing behavior

## Conclusion

This project demonstrates dynamic flow rule management in SDN using time-based control. It shows how the controller manages rule creation, expiration, and blocking, affecting overall network behavior.

## References

- POX Documentation
- Mininet Documentation
- OpenFlow Specification
