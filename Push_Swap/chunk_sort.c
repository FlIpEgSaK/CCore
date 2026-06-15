#include "push_swap.h"

static int	chunk_size(int n)
{
	if (n <= 100)
		return (13);
	else if (n <= 500)
		return (35);
	else
		return (55);
}

static void	bring_target_to_top_b(t_stack *b, int target)
{
	int	pos;

	pos = get_position(b->head, target);
	if (pos <= b->size / 2)
	{
		while (pos-- > 0)
			rb(b, false);
	}
	else
	{
		while (pos++ < b->size)
			rrb(b, false);
	}
}

static void	push_chunks_to_b(t_stack *a, t_stack *b, int chunk)
{
	int	i;

	i = 0;
	while (a->size > 0)
	{
		if (a->head->final_index <= i)
		{
			pb(b, a, false);
			rb(b, false);
			i++;
		}
		else if (a->head->final_index <= i + chunk)
		{
			pb(b, a, false);
			i++;
		}
		else
			ra(a, false);
	}
}

static void	restore_sorted_a(t_stack *a, t_stack *b)
{
	int	target;

	target = b->size - 1;
	while (b->size > 0)
	{
		bring_target_to_top_b(b, target);
		pa(a, b, false);
		target--;
	}
}

void	chunk_sort(t_stack *a, t_stack *b)
{
	push_chunks_to_b(a, b, chunk_size(a->size));
	restore_sorted_a(a, b);
}
