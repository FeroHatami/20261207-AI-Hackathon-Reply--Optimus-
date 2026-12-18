"""Thin adapters. Everything the agent knows about the world goes through WorldAdapter.

StandinAdapter  -> the company we wrote ourselves (wsa/standin). Works today.
RealWorldSimAdapter -> the a4sx World-Sim. NOT IMPLEMENTED: the interface was not
                       available when this was written. Fill in the six methods.
"""


class AccessDenied(Exception):
    pass


class WorldAdapter:
    def now(self):  # simulated day as an integer (days since 2026-01-01)
        raise NotImplementedError

    def wait_until(self, day):
        raise NotImplementedError

    def helpdesk_request(self, system, role, justification="", approver=None):
        raise NotImplementedError

    def helpdesk_status(self, ticket):  # -> {"status": OPEN|GRANTED|REJECTED, "message": str}
        raise NotImplementedError

    def resources(self, system):  # -> list of resource names readable in that system
        raise NotImplementedError

    def read(self, system, resource):  # -> raw text exactly as the system returns it
        raise NotImplementedError


class StandinAdapter(WorldAdapter):
    """Agent's view of the STAND-IN company. wait_until() advances the simulation itself."""

    def __init__(self, company, user="agent", on_day=None):
        self.c, self.user, self.on_day = company, user, on_day

    def now(self):
        return self.c.day

    def wait_until(self, day):
        while self.c.day < day:
            if self.on_day:
                self.on_day(self.c)
            self.c.step()

    def helpdesk_request(self, system, role, justification="", approver=None):
        return self.c.helpdesk_request(self.user, system, role, justification, approver)

    def helpdesk_status(self, ticket):
        return self.c.helpdesk_status(ticket)

    def resources(self, system):
        from wsa.standin.company import RESOURCES
        return RESOURCES.get(system, [])

    def read(self, system, resource):
        from wsa.standin.company import AccessDenied as AD
        try:
            return self.c.read(system, resource, user=self.user)
        except AD as e:
            raise AccessDenied(str(e))


class RealWorldSimAdapter(WorldAdapter):
    """TODO when the organisers hand out access. Start with read() and resources(),
    then run `python3 -m wsa.recorder` at once: each system forgets after 30 real minutes."""

    SECONDS_PER_DAY = 30  # from the brief

    def __init__(self, **config):
        self.config = config
        raise NotImplementedError("World-Sim access details were not available. See PLAN.md section 3.")
