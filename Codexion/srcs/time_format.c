/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   time_format.c                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil                               +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/16 14:51:00 by fida-sil          #+#    #+#             */
/*   Updated: 2026/11/16 14:51:00 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"
#include <string.h>
#include <unistd.h>

static void	append_number(char *line, int *position, long number)
{
	char	digits[20];
	int		count;

	count = 0;
	while (number > 0 && count < 20)
	{
		digits[count] = '0' + number % 10;
		number /= 10;
		count++;
	}
	if (count == 0)
		digits[count++] = '0';
	while (count > 0)
		line[(*position)++] = digits[--count];
}

static int	write_all(char *line, int length)
{
	int		offset;
	int		written;

	offset = 0;
	while (offset < length)
	{
		written = write(1, line + offset, length - offset);
		if (written <= 0)
			return (report_error("Error: write failed\n"), 0);
		offset += written;
	}
	return (1);
}

int	write_log_line(long timestamp, int id, const char *msg)
{
	char	line[128];
	int		position;
	int		index;

	position = 0;
	append_number(line, &position, timestamp);
	line[position++] = ' ';
	append_number(line, &position, id);
	line[position++] = ' ';
	index = 0;
	while (msg[index])
		line[position++] = msg[index++];
	line[position++] = '\n';
	return (write_all(line, position));
}

void	report_error(const char *msg)
{
	int	length;
	int	offset;
	int	written;

	length = strlen(msg);
	offset = 0;
	while (offset < length)
	{
		written = write(2, msg + offset, length - offset);
		if (written <= 0)
			return ;
		offset += written;
	}
}
