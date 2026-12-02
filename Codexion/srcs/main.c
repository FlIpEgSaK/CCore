/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+           */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <string.h>

int	main(int argc, char **argv)
{
	t_sim	sim;
	int		result;

	memset(&sim, 0, sizeof(sim));
	if (!parse_args(argc, argv, &sim))
		return (report_error("Error: invalid arguments\n"), 1);
	if (!init_sim(&sim))
	{
		report_error("Error: simulation initialization failed\n");
		cleanup_sim(&sim);
		return (1);
	}
	result = run_simulation(&sim);
	cleanup_sim(&sim);
	return (result);
}
