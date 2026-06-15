#include "push_swap.h"

static void	swap(t_stack_node **head)
{
	t_stack_node	*first;
	t_stack_node	*second;

	if (!head || !*head || !(*head)->next)
		return ;
	first = *head;
	second = first->next;
	first->next = second->next;
	if (second->next)
		second->next->prev = first;
	second->prev = NULL;
	second->next = first;
	first->prev = second;
	*head = second;
}

void	sa(t_stack *a, bool checker)
{
	swap(&a->head);
	if (!checker)
		write(1, "sa\n", 3);
}

void	sb(t_stack *b, bool checker)
{
	swap(&b->head);
	if (!checker)
		write(1, "sb\n", 3);
}

void	ss(t_stack *a, t_stack *b, bool checker)
{
	swap(&a->head);
	swap(&b->head);
	if (!checker)
		write(1, "ss\n", 3);
}
