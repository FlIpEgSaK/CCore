/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   parse.c                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <limits.h>
#include <string.h>

static int	parse_number(char *text, int allow_zero, int *out)
{
	int	value;
	int	index;
	int	digit;

	value = 0;
	index = 0;
	if (text[0] == '\0')
		return (0);
	while (text[index])
	{
		if (text[index] < '0' || text[index] > '9')
			return (0);
		digit = text[index] - '0';
		if (value > (INT_MAX - digit) / 10)
			return (0);
		value = value * 10 + digit;
		index++;
	}
	if (value == 0 && !allow_zero)
		return (0);
	*out = value;
	return (1);
}

int	parse_args(int argc, char **argv, t_sim *sim)
{
	int	values[7];
	int	index;

	if (argc != 9)
		return (0);
	index = 0;
	while (index < 7)
	{
		if (!parse_number(argv[index + 1], index == 6, &values[index]))
			return (0);
		index++;
	}
	if (strcmp(argv[8], "fifo") && strcmp(argv[8], "edf"))
		return (0);
	sim->coder_count = values[0];
	sim->time_to_burnout = values[1];
	sim->time_to_compile = values[2];
	sim->time_to_debug = values[3];
	sim->time_to_refactor = values[4];
	sim->required_compiles = values[5];
	sim->dongle_cooldown = values[6];
	sim->scheduler = SCHED_POLICY_FIFO;
	if (!strcmp(argv[8], "edf"))
		sim->scheduler = SCHED_POLICY_EDF;
	return (1);
}
