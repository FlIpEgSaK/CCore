#include "push_swap.h"

static void	push(t_stack *dest, t_stack *src)
{
	t_stack_node	*node_to_push;

	if (!src || src->head == NULL)
		return ;
	node_to_push = src->head;
	src->head = src->head->next;
	if (src->head)
		src->head->prev = NULL;
	src->size--;
	node_to_push->prev = NULL;
	if (dest->head == NULL)
	{
		dest->head = node_to_push;
		node_to_push->next = NULL;
	}
	else
	{
		node_to_push->next = dest->head;
		node_to_push->next->prev = node_to_push;
		dest->head = node_to_push;
	}
	dest->size++;
}

void	pa(t_stack *a, t_stack *b, bool checker)
{
	push(a, b);
	if (!checker)
		write(1, "pa\n", 3);
}

void	pb(t_stack *b, t_stack *a, bool checker)
{
	push(b, a);
	if (!checker)
		write(1, "pb\n", 3);
}
