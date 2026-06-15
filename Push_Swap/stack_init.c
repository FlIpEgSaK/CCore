#include "push_swap.h"

static int	ft_atoii(const char *str, int *out)
{
	long	nbr;
	int		sign;
	int		i;

	nbr = 0;
	sign = 1;
	i = 0;
	while (str[i] && (str[i] == ' ' || str[i] == '\t' || str[i] == '\n'
			|| str[i] == '\r' || str[i] == '\v' || str[i] == '\f'))
		i++;
	if (str[i] == '+')
		i++;
	else if (str[i] == '-')
	{
		sign *= -1;
		i++;
	}
	while (str[i] >= '0' && str[i] <= '9')
	{
		nbr = nbr * 10 + (str[i] - '0');
		if ((sign == 1 && nbr > INT_MAX) || (sign == -1 && nbr > 2147483648L))
			return (1);
		i++;
	}
	return (*out = (int)(nbr * sign), 0);
}

void	stack_init(t_stack *a, char **argv, bool flag_argc_2)
{
	int		nbr;
	int		i;

	i = 0;
	while (argv[i])
	{
		if (error_syntax(argv[i]))
			error_free(a, argv, flag_argc_2);
		if (ft_atoii(argv[i], &nbr))
			error_free(a, argv, flag_argc_2);
		if (error_repetition(a->head, nbr))
			error_free(a, argv, flag_argc_2);
		append_node(a, nbr);
		++i;
	}
}
