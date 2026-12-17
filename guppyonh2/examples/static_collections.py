"""Fixed collection operations can simplify away before H2 QIR emission."""
from guppylang import guppy
from guppylang.std.builtins import output
from guppylang.std.collections.stack import empty_stack
from guppylang.std.collections.queue import empty_queue
from guppylang.std.quantum import qubit, measure
from _checks import check_program


@guppy
def main() -> None:
    stack = empty_stack[int, 4]()
    stack.push(3)
    stack.push(5)
    output('stack_first', stack.pop())
    output('stack_second', stack.pop())
    stack.discard_empty()
    queue = empty_queue[int, 4]()
    queue.push(3)
    queue.push(5)
    output('queue_first', queue.pop())
    output('queue_second', queue.pop())
    queue.discard_empty()
    q = qubit()
    output('probe', measure(q).read())


if __name__ == '__main__':
    check_program(main)
