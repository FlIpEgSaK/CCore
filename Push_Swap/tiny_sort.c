#include "push_swap.h"

static int	get_min_pos(t_stack_node *a)
{
	long	min;
	int		pos;
	int		i;

	min = LONG_MAX;
	pos = 0;
	i = 0;
	while (a)
	{
		if (a->value < min)
		{
			min = a->value;
			pos = i;
		}
		i++;
		a = a->next;
	}
	return (pos);
}

static void	push_min_to_b(t_stack *a, t_stack *b)
{
	int	pos;

	pos = get_min_pos(a->head);
	bring_to_top(a, pos);
	pb(b, a, false);
}

void	handle_small(t_stack *a, t_stack *b)
{
	int	pushes;

	pushes = a->size - 3;
	while (pushes > 0)
	{
		push_min_to_b(a, b);
		pushes--;
	}
	tiny_sort(a);
	if (b->size == 2 && b->head->final_index < b->head->next->final_index)
		sb(b, false);
	while (b->size > 0)
		pa(a, b, false);
}

void	tiny_sort(t_stack *a)
{
	t_stack_node	*biggest;

	if (stack_sorted(a->head))
		return ;
	biggest = find_biggest(a->head);
	if (biggest == a->head)
		ra(a, false);
	else if (biggest == a->head->next)
		rra(a, false);
	if (a->head->value > a->head->next->value)
		sa(a, false);
}
