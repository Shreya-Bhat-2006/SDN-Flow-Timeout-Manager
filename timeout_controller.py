from pox.core import core
import pox.openflow.libopenflow_01 as of
import time

# Logger to print messages in POX terminal
log = core.getLogger()


class TimeoutSwitch(object):
    def __init__(self, connection):
        # Store switch connection
        self.connection = connection

        # Start timer when switch connects
        self.start_time = time.time()

        # Listen for PacketIn events from switch
        connection.addListeners(self)

    def _handle_PacketIn(self, event):
        # Get current time and calculate elapsed time
        current_time = time.time()
        elapsed = current_time - self.start_time

        # Extract packet from event
        packet = event.parsed

        # -------------------------------
        # PHASE 1: Normal forwarding (0–15 seconds)
        # Install flow rule and allow traffic
        # -------------------------------
        if elapsed < 15:

            # Create flow rule
            msg = of.ofp_flow_mod()

            # Match packets similar to incoming packet
            msg.match = of.ofp_match.from_packet(packet)

            # Action: flood packet to all ports
            msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))

            # Rule will be removed if idle for 5 seconds
            msg.idle_timeout = 5

            # Rule will be removed after 15 seconds regardless of traffic
            msg.hard_timeout = 15

            # Send flow rule to switch
            self.connection.send(msg)

            # Also forward the current packet immediately
            msg2 = of.ofp_packet_out()
            msg2.data = event.ofp
            msg2.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
            self.connection.send(msg2)

            # Log message
            log.info("PHASE 1 (ALLOW): Flow installed (%.2f sec)" % elapsed)

        # -------------------------------
        # PHASE 2: Rule expiry + reinstall (15–30 seconds)
        # Old rule expires, new rule is installed again
        # -------------------------------
        elif 15 <= elapsed < 30:

            # Create new flow rule again
            msg = of.ofp_flow_mod()
            msg.match = of.ofp_match.from_packet(packet)
            msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))

            # Shorter timeout to demonstrate expiry quickly
            msg.idle_timeout = 5
            msg.hard_timeout = 10

            # Send new rule to switch
            self.connection.send(msg)

            # Forward current packet
            msg2 = of.ofp_packet_out()
            msg2.data = event.ofp
            msg2.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
            self.connection.send(msg2)

            # Log message
            log.info("PHASE 2 (REINSTALL): Rule expired, new rule installed (%.2f sec)" % elapsed)

        # -------------------------------
        # PHASE 3: Blocking traffic (after 30 seconds)
        # Do not install rule, so packets are dropped
        # -------------------------------
        else:
            # No flow rule is installed
            # No packet_out is sent
            # Switch will drop the packet

            log.info("PHASE 3 (BLOCK): Packet dropped, no rule installed (%.2f sec)" % elapsed)


# Entry point of POX controller
def launch():

    # Called when switch connects to controller
    def start_switch(event):
        log.info("Switch connected")

        # Create TimeoutSwitch object for this connection
        TimeoutSwitch(event.connection)

    # Listen for switch connection event
    core.openflow.addListenerByName("ConnectionUp", start_switch)