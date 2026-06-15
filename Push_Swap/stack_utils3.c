#include "push_swap.h"

t_stack_node	*find_biggest(t_stack_node *stack)
{
	long			biggest;
	t_stack_node	*biggest_node;

	if (NULL == stack)
		return (NULL);
	biggest = LONG_MIN;
	biggest_node = stack;
	while (stack)
	{
		if (stack->value > biggest)
		{
			biggest = stack->value;
			biggest_node = stack;
		}
		stack = stack->next;
	}
	return (biggest_node);
}

void	append_node(t_stack *stack, int nbr)
{
	t_stack_node	*node;
	t_stack_node	*last_node;

	if (NULL == stack)
		return ;
	node = malloc(sizeof(t_stack_node));
	if (!node)
		return ;
	node->next = NULL;
	node->value = nbr;
	node->final_index = -1;
	node->prev = NULL;
	if (!stack->head)
		stack->head = node;
	else
	{
		last_node = find_last_node(stack->head);
		last_node->next = node;
		node->prev = last_node;
	}
	stack->size++;
}
