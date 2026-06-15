#include "push_swap.h"

static void	rotate(t_stack_node **stack)
{
	t_stack_node	*last;
	t_stack_node	*new_head;
	t_stack_node	*head;

	if (!stack || !*stack || !(*stack)->next)
		return ;
	head = *stack;
	new_head = head->next;
	last = find_last_node(head);
	new_head->prev = NULL;
	head->next = NULL;
	head->prev = last;
	last->next = head;
	*stack = new_head;
}

void	ra(t_stack *a, bool checker)
{
	rotate(&a->head);
	if (!checker)
		write(1, "ra\n", 3);
}

void	rb(t_stack *b, bool checker)
{
	rotate(&b->head);
	if (!checker)
		write(1, "rb\n", 3);
}

void	rr(t_stack *a, t_stack *b, bool checker)
{
	rotate(&b->head);
	rotate(&a->head);
	if (!checker)
		write(1, "rr\n", 3);
}
