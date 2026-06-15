#include "push_swap.h"

static void	reverse_rotate(t_stack_node **stack)
{
	t_stack_node	*last;
	t_stack_node	*before_last;

	if (!stack || !*stack || !(*stack)->next)
		return ;
	last = find_last_node(*stack);
	before_last = last->prev;
	before_last->next = NULL;
	last->prev = NULL;
	last->next = *stack;
	(*stack)->prev = last;
	*stack = last;
}

void	rra(t_stack *a, bool checker)
{
	reverse_rotate(&a->head);
	if (!checker)
		write(1, "rra\n", 4);
}

void	rrb(t_stack *b, bool checker)
{
	reverse_rotate(&b->head);
	if (!checker)
		write(1, "rrb\n", 4);
}

void	rrr(t_stack *a, t_stack *b, bool checker)
{
	reverse_rotate(&a->head);
	reverse_rotate(&b->head);
	if (!checker)
		write(1, "rrr\n", 4);
}
