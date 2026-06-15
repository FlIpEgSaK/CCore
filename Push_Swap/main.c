#include "push_swap.h"

static int	parse_input(t_stack *a, int ac, char **av, char ***free_argv)
{
	char	**input;

	input = av;
	if (ac == 1)
		return (0);
	if (ac == 2 && !av[1][0])
		return (write(2, "Error\n", 6), 1);
	if (ac == 2)
	{
		input = ft_split(av[1], ' ');
		if (!input)
			return (write(2, "Error\n", 6), 1);
		if (!*input)
		{
			free_matrix(input);
			return (write(2, "Error\n", 6), 1);
		}
		*free_argv = input;
		stack_init(a, input, true);
	}
	else
		stack_init(a, av + 1, false);
	return (0);
}

static void	sort_stack(t_stack *a, t_stack *b)
{
	if (a->size == 2)
		sa(a, false);
	else if (a->size == 3)
		tiny_sort(a);
	else if (a->size <= 5 && a->size > 3)
		handle_small(a, b);
	else
		chunk_sort(a, b);
}

int	main(int ac, char **av)
{
	t_stack	a;
	t_stack	b;
	char	**free_argv;

	a.head = NULL;
	b.head = NULL;
	free_argv = NULL;
	a.size = 0;
	b.size = 0;
	if (parse_input(&a, ac, av, &free_argv))
		return (1);
	assign_indexes(a.head);
	if (!stack_sorted(a.head))
		sort_stack(&a, &b);
	free_stack(&a);
	if (free_argv)
		free_matrix(free_argv);
	return (0);
}
