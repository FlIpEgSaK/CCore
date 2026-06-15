#include "push_swap.h"

static int	count_nodes(t_stack_node *a)
{
	int	n;

	n = 0;
	while (a)
	{
		n++;
		a = a->next;
	}
	return (n);
}

static void	fill_nodes(t_stack_node **nodes, t_stack_node *a)
{
	int	i;

	i = 0;
	while (a)
	{
		nodes[i] = a;
		i++;
		a = a->next;
	}
}

static void	ms_merge(t_merge *c, t_range rg)
{
	int	i;
	int	j;
	int	k;

	i = rg.l;
	j = rg.m + 1;
	k = rg.l;
	while (i <= rg.m && j <= rg.r)
	{
		if (c->a[i]->value <= c->a[j]->value)
			c->t[k++] = c->a[i++];
		else
			c->t[k++] = c->a[j++];
	}
	while (i <= rg.m)
		c->t[k++] = c->a[i++];
	while (j <= rg.r)
		c->t[k++] = c->a[j++];
	i = rg.l;
	while (i <= rg.r)
	{
		c->a[i] = c->t[i];
		i++;
	}
}

static void	ms_sort(t_merge *c)
{
	int		w;
	int		l;
	t_range	rg;

	w = 1;
	while (w < c->n)
	{
		l = 0;
		while (l < c->n - w)
		{
			rg.l = l;
			rg.m = l + w - 1;
			rg.r = l + (2 * w) - 1;
			if (rg.r >= c->n)
				rg.r = c->n - 1;
			ms_merge(c, rg);
			l = l + (2 * w);
		}
		w = w * 2;
	}
}

void	assign_indexes(t_stack_node *a)
{
	t_merge	c;
	int		i;

	c.n = count_nodes(a);
	if (c.n < 2)
		return ;
	c.a = malloc(sizeof(*c.a) * c.n);
	c.t = malloc(sizeof(*c.t) * c.n);
	if (!c.a || !c.t)
	{
		free(c.a);
		free(c.t);
		return ;
	}
	fill_nodes(c.a, a);
	ms_sort(&c);
	i = 0;
	while (i < c.n)
	{
		c.a[i]->final_index = i;
		i++;
	}
	free(c.a);
	free(c.t);
}
