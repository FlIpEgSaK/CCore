#include "push_swap.h"

t_stack_node	*find_last_node(t_stack_node *head)
{
	if (head == NULL)
		return (NULL);
	while (head->next)
		head = head->next;
	return (head);
}

t_stack_node	*find_smallest(t_stack_node *stack)
{
	long			smallest;
	t_stack_node	*smallest_node;

	if (stack == NULL)
		return (NULL);
	smallest = LONG_MAX;
	smallest_node = stack;
	while (stack)
	{
		if (stack->value < smallest)
		{
			smallest = stack->value;
			smallest_node = stack;
		}
		stack = stack->next;
	}
	return (smallest_node);
}

bool	stack_sorted(t_stack_node *stack)
{
	if (stack == NULL)
		return (1);
	while (stack->next)
	{
		if (stack->value > stack->next->value)
			return (false);
		stack = stack->next;
	}
	return (true);
}

int	get_position(t_stack_node *stack, int final_index)
{
	int	pos;

	pos = 0;
	while (stack)
	{
		if (stack->final_index == final_index)
			return (pos);
		pos++;
		stack = stack->next;
	}
	return (-1);
}

void	bring_to_top(t_stack *a, int pos)
{
	if (pos < 0)
		return ;
	if (pos <= a->size / 2)
	{
		while (pos-- > 0)
			ra(a, false);
	}
	else
	{
		while (pos++ < a->size)
			rra(a, false);
	}
}
